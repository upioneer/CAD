#!/usr/bin/env python3
"""
Check and optionally refresh local .skills/cad-tools against its upstream GitHub source.

Configuration is loaded from project root .env (fallback environment variables):
  CAD_TOOLS_UPSTREAM_REPO   (default: upioneer/code-scaffold)
  CAD_TOOLS_UPSTREAM_BRANCH (default: main)
  CAD_TOOLS_UPSTREAM_PATH   (default: .skills/cad-tools)
  GITHUB_TOKEN              (optional bearer token for higher API rate limits)

Usage:
  python project_details/playbooks/sync_cad_tools_skill.py --check
  python project_details/playbooks/sync_cad_tools_skill.py --apply

Exit codes:
  0  UP_TO_DATE (--check) or UPDATED (--apply)
  1  Network, config, or integrity error
  2  OUT_OF_SYNC (--check)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / ".env"
SHA_STAMP_NAME = ".upstream_sha"
USER_AGENT = "cad-tools-sync/1.0"


def load_dotenv(path: Path) -> Dict[str, str]:
    values: Dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key:
            values[key] = val
    return values


def get_cfg(env_map: Dict[str, str], key: str, default: str = "") -> str:
    val = os.environ.get(key)
    if val:
        return val.strip()
    val = env_map.get(key)
    if val:
        return val.strip()
    return default


def http_get_bytes(url: str, token: str = "") -> bytes:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def matches_upstream_blob(local_path: Path, upstream_sha: str) -> bool:
    data = local_path.read_bytes()
    if git_blob_sha1(data) == upstream_sha:
        return True
    # Tolerate Windows CRLF checkout against LF git blob SHA
    lf_data = data.replace(b"\r\n", b"\n")
    if lf_data != data and git_blob_sha1(lf_data) == upstream_sha:
        return True
    return False


def read_meta_version(path: Path) -> str:
    if not path.is_file():
        return "missing"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return str(data.get("version", "unknown"))
    except Exception:
        return "invalid"


def safe_resolve_under(base: Path, rel_posix: str) -> Path:
    parts = [p for p in rel_posix.split("/") if p]
    target = (base.joinpath(*parts)).resolve()
    base_res = base.resolve()
    if base_res not in target.parents and target != base_res:
        raise ValueError(f"Refusing path outside skill root: {rel_posix}")
    return target


def fetch_upstream_state(
    repo: str, branch: str, skill_path: str, token: str
) -> Tuple[str, str, str, str, Dict[str, str]]:
    norm_path = skill_path.strip("/")
    q_branch = urllib.parse.quote(branch, safe="")
    q_path = urllib.parse.quote(norm_path, safe="/")
    commits_url = f"https://api.github.com/repos/{repo}/commits?sha={q_branch}&path={q_path}&per_page=1"
    commits = json.loads(http_get_bytes(commits_url, token=token).decode("utf-8"))
    if not commits:
        raise RuntimeError(f"No upstream commits found for {repo}@{branch}:{norm_path}")

    latest = commits[0]
    upstream_sha = str(latest["sha"])
    upstream_date = str(latest["commit"]["committer"]["date"])
    upstream_msg = str(latest["commit"]["message"]).splitlines()[0].strip()

    meta_url = f"https://raw.githubusercontent.com/{repo}/{upstream_sha}/{norm_path}/meta.json"
    meta = json.loads(http_get_bytes(meta_url, token=token).decode("utf-8"))
    upstream_version = str(meta.get("version", "unknown"))

    tree_url = f"https://api.github.com/repos/{repo}/git/trees/{upstream_sha}?recursive=1"
    tree_resp = json.loads(http_get_bytes(tree_url, token=token).decode("utf-8"))
    if tree_resp.get("truncated"):
        raise RuntimeError("Upstream git tree response was truncated.")

    prefix = norm_path + "/"
    blobs: Dict[str, str] = {}
    for entry in tree_resp.get("tree", []):
        if entry.get("type") != "blob":
            continue
        epath = str(entry.get("path", ""))
        if epath.startswith(prefix):
            rel = epath[len(prefix):]
            blobs[rel] = str(entry["sha"])

    return upstream_sha, upstream_date, upstream_msg, upstream_version, blobs


def compare_local_and_upstream(
    local_root: Path, upstream_blobs: Dict[str, str]
) -> Tuple[List[str], List[str], List[str]]:
    added: List[str] = []
    modified: List[str] = []
    removed: List[str] = []

    for rel, blob_sha in sorted(upstream_blobs.items()):
        lpath = safe_resolve_under(local_root, rel)
        if not lpath.is_file():
            added.append(rel)
        elif not matches_upstream_blob(lpath, blob_sha):
            modified.append(rel)

    if local_root.is_dir():
        for lpath in sorted(local_root.rglob("*")):
            if not lpath.is_file():
                continue
            rel = lpath.relative_to(local_root).as_posix()
            if rel == SHA_STAMP_NAME:
                continue
            if rel not in upstream_blobs:
                removed.append(rel)

    return added, modified, removed


def apply_sync(
    repo: str,
    upstream_sha: str,
    skill_path: str,
    local_root: Path,
    to_download: List[str],
    to_remove: List[str],
    token: str,
) -> None:
    norm_path = skill_path.strip("/")
    local_root.mkdir(parents=True, exist_ok=True)
    for rel in to_download:
        q_rel = urllib.parse.quote(rel, safe="/")
        url = f"https://raw.githubusercontent.com/{repo}/{upstream_sha}/{norm_path}/{q_rel}"
        data = http_get_bytes(url, token=token)
        dest = safe_resolve_under(local_root, rel)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)

    for rel in to_remove:
        target = safe_resolve_under(local_root, rel)
        if target.is_file():
            target.unlink()
            # Clean empty parent dirs strictly inside local_root
            parent = target.parent
            while parent != local_root.resolve():
                try:
                    parent.rmdir()
                except OSError:
                    break
                parent = parent.parent

    (local_root / SHA_STAMP_NAME).write_text(upstream_sha + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check/sync .skills/cad-tools from upstream GitHub.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Check local skill against upstream (default).")
    mode.add_argument("--apply", action="store_true", help="Download upstream changes into local skill.")
    args = parser.parse_args()

    env_map = load_dotenv(ENV_PATH)
    repo = get_cfg(env_map, "CAD_TOOLS_UPSTREAM_REPO", "upioneer/code-scaffold")
    branch = get_cfg(env_map, "CAD_TOOLS_UPSTREAM_BRANCH", "main")
    skill_path = get_cfg(env_map, "CAD_TOOLS_UPSTREAM_PATH", ".skills/cad-tools").strip("/")
    token = get_cfg(env_map, "GITHUB_TOKEN", "")
    local_root = safe_resolve_under(PROJECT_ROOT, skill_path)

    local_version = read_meta_version(local_root / "meta.json")
    stamp_path = local_root / SHA_STAMP_NAME
    local_sha = stamp_path.read_text(encoding="utf-8").strip() if stamp_path.is_file() else "none"

    try:
        upstream_sha, upstream_date, upstream_msg, upstream_version, upstream_blobs = fetch_upstream_state(
            repo, branch, skill_path, token
        )
    except urllib.error.HTTPError as exc:
        print(f"ERROR: GitHub HTTP {exc.code} while checking {repo}@{branch}:{skill_path}: {exc.reason}")
        return 1
    except Exception as exc:
        print(f"ERROR: Failed to query upstream skill: {exc}")
        return 1

    added, modified, removed = compare_local_and_upstream(local_root, upstream_blobs)
    total_changes = len(added) + len(modified) + len(removed)

    print(f"Upstream : {repo}@{branch}:{skill_path}")
    print(f"Commit   : {upstream_sha[:8]} ({upstream_date}) {upstream_msg}")
    print(f"Version  : local v{local_version} vs upstream v{upstream_version}")
    print(f"Stamp    : local {local_sha[:8] if local_sha != 'none' else 'none'} vs upstream {upstream_sha[:8]}")
    print(f"Diff     : added={len(added)}, modified={len(modified)}, removed={len(removed)}")

    if added:
        print("Added    : " + ", ".join(added))
    if modified:
        print("Modified : " + ", ".join(modified))
    if removed:
        print("Removed  : " + ", ".join(removed))

    in_sync = (local_version == upstream_version) and (total_changes == 0)

    if args.apply:
        if in_sync:
            stamp_path.write_text(upstream_sha + "\n", encoding="utf-8")
            print("STATUS: UP_TO_DATE (no files changed)")
            return 0
        try:
            apply_sync(repo, upstream_sha, skill_path, local_root, added + modified, removed, token)
        except Exception as exc:
            print(f"ERROR: Failed to apply upstream sync: {exc}")
            return 1
        new_version = read_meta_version(local_root / "meta.json")
        print(f"STATUS: UPDATED (v{local_version} -> v{new_version}, commit {upstream_sha[:8]})")
        return 0

    if in_sync:
        if local_sha != upstream_sha:
            stamp_path.write_text(upstream_sha + "\n", encoding="utf-8")
        print("STATUS: UP_TO_DATE")
        return 0

    print("STATUS: OUT_OF_SYNC")
    return 2


if __name__ == "__main__":
    sys.exit(main())
