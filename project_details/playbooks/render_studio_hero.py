#!/usr/bin/env python3
"""
Reusable Headless Blender 4.5 Cycles Studio Hero Renderer.

Matches the Dual Tandem Catalog Image Standard graphic fidelity, seamless
light studio floor, grounded shadows, AgX tone mapping, and curated PBR
material palette (polymer, metal, realistic procedural wood, and acrylic)
established by src/elegoo-neptune-3-spool/thumbnail.png.

Usage:
    "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe" \
        --background --python project_details/playbooks/render_studio_hero.py \
        -- <manifest.json>

Manifest JSON:
    Single job dict or list of job dicts. Each job:
      {
        "output": "path/to/thumbnail.png",
        "size": 640,
        "samples": 64,
        "az_deg": -35.0,
        "el_deg": 28.0,
        "lens_mm": 55.0,
        "margin": 0.11,
        "ground_assembly": true,
        "target_offset": [0, 0, 0],
        "objects": [
          {
            "stl": "path/to/part.stl",
            "material": "petg_slate",
            "rot_xyz_deg": [0, 0, 0],
            "loc": [0, 0, 0],
            "scale": [1, 1, 1],
            "ground_z": true,
            "smooth_angle_deg": 35.0,
            "mirror_x": false
          }
        ]
      }
"""

import json
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector


def _clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _add_noise_bump(nt, bsdf, scale=420.0, detail=6.0, strength=0.012, distance=0.002):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = 0.55
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def _build_wood_material(
    name,
    color_light,
    color_dark,
    grain_scale=(0.018, 0.018, 0.003),
    wave_scale=2.2,
    distortion=7.5,
    bump_strength=0.035,
    rough_lo=0.40,
    rough_hi=0.56,
    coat=0.0,
):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.25

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = grain_scale

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = wave_scale
    wave.inputs["Distortion"].default_value = distortion
    wave.inputs["Detail"].default_value = 5.0
    wave.inputs["Detail Scale"].default_value = 2.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = (*color_dark, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (*color_light, 1.0)

    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.inputs["From Min"].default_value = 0.0
    r_map.inputs["From Max"].default_value = 1.0
    r_map.inputs["To Min"].default_value = rough_hi
    r_map.inputs["To Max"].default_value = rough_lo

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(tc.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], wave.inputs["Phase Offset"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(wave.outputs["Fac"], r_map.inputs["Value"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _get_material(preset, cache, obj_span=100.0):
    key = f"{preset}_{round(obj_span, 1)}" if preset.startswith("wood_") else preset
    if key in cache:
        return cache[key]

    if preset in (
        "wood_pine",
        "wood_birch",
        "wood_basswood_natural",
        "wood_basswood_black",
    ):
        # Scale fine linear grain relative to object span so boards and sheets look real.
        base_f = 1.0 / max(obj_span * 0.22, 1.0)
        if preset == "wood_pine":
            mat = _build_wood_material(
                key,
                color_light=(0.56, 0.38, 0.20),
                color_dark=(0.36, 0.22, 0.10),
                grain_scale=(base_f * 0.18, base_f * 2.4, base_f * 2.4),
                wave_scale=2.2,
                distortion=2.4,
                bump_strength=0.018,
                rough_lo=0.46,
                rough_hi=0.60,
            )
        elif preset == "wood_birch":
            mat = _build_wood_material(
                key,
                color_light=(0.72, 0.56, 0.36),
                color_dark=(0.54, 0.39, 0.23),
                grain_scale=(base_f * 0.16, base_f * 2.8, base_f * 2.8),
                wave_scale=2.0,
                distortion=1.9,
                bump_strength=0.012,
                rough_lo=0.40,
                rough_hi=0.52,
                coat=0.06,
            )
        elif preset == "wood_basswood_natural":
            mat = _build_wood_material(
                key,
                color_light=(0.66, 0.49, 0.30),
                color_dark=(0.50, 0.35, 0.20),
                grain_scale=(base_f * 2.6, base_f * 0.20, base_f * 2.6),
                wave_scale=2.4,
                distortion=2.0,
                bump_strength=0.016,
                rough_lo=0.44,
                rough_hi=0.58,
            )
        else:  # wood_basswood_black
            mat = _build_wood_material(
                key,
                color_light=(0.044, 0.044, 0.046),
                color_dark=(0.025, 0.025, 0.028),
                grain_scale=(base_f * 0.22, base_f * 3.0, base_f * 3.0),
                wave_scale=2.6,
                distortion=2.1,
                bump_strength=0.016,
                rough_lo=0.40,
                rough_hi=0.56,
            )
        cache[key] = mat
        return mat

    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    polymer_presets = {
        "petg_slate": ((0.15, 0.19, 0.25), 0.36, 0.45, 0.012),
        "petg_teal": ((0.07, 0.42, 0.45), 0.34, 0.48, 0.012),
        "petg_plum": ((0.34, 0.19, 0.31), 0.36, 0.45, 0.012),
        "petg_charcoal": ((0.055, 0.060, 0.072), 0.36, 0.45, 0.012),
        "petg_amber": ((0.48, 0.23, 0.10), 0.34, 0.48, 0.012),
    }

    if preset in polymer_presets:
        rgb, rough, spec, bump_s = polymer_presets[preset]
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Specular IOR Level"].default_value = spec
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.08
            bsdf.inputs["Coat Roughness"].default_value = 0.28
        noise_scale = max(12.0, 260.0 / max(obj_span, 1.0))
        _add_noise_bump(nt, bsdf, scale=noise_scale, detail=6.0, strength=bump_s, distance=0.05)
    elif preset == "metal_brass":
        bsdf.inputs["Base Color"].default_value = (0.76, 0.56, 0.24, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.88
        bsdf.inputs["Roughness"].default_value = 0.26
    elif preset == "metal_steel":
        bsdf.inputs["Base Color"].default_value = (0.74, 0.76, 0.78, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.92
        bsdf.inputs["Roughness"].default_value = 0.24
    elif preset == "acrylic_magenta_glow":
        bsdf.inputs["Base Color"].default_value = (0.95, 0.04, 0.46, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.18
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.06, 0.48, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 1.9
    elif preset == "acrylic_sunset_diffuser":
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.12
        ramp.color_ramp.elements[0].color = (1.0, 0.42, 0.10, 1.0)
        mid = ramp.color_ramp.elements.new(0.50)
        mid.color = (0.95, 0.12, 0.48, 1.0)
        ramp.color_ramp.elements[2].position = 0.88
        ramp.color_ramp.elements[2].color = (0.28, 0.08, 0.65, 1.0)
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        # After rx=+90 deg transform_apply, vertical screen axis is Z.
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.35
        if "Emission Color" in bsdf.inputs:
            nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 0.95
    elif preset == "acrylic_black_gloss":
        bsdf.inputs["Base Color"].default_value = (0.015, 0.015, 0.018, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.12
        bsdf.inputs["Specular IOR Level"].default_value = 0.65
    elif preset == "acrylic_white_satin":
        bsdf.inputs["Base Color"].default_value = (0.94, 0.94, 0.96, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.16
        bsdf.inputs["Specular IOR Level"].default_value = 0.55
    else:
        raise ValueError(f"Unknown material preset: {preset}")

    cache[key] = mat
    return mat


def _world_bbox(objs):
    mins = Vector((float("inf"), float("inf"), float("inf")))
    maxs = Vector((float("-inf"), float("-inf"), float("-inf")))
    for obj in objs:
        mw = obj.matrix_world
        for c in obj.bound_box:
            wc = mw @ Vector(c)
            mins.x = min(mins.x, wc.x)
            mins.y = min(mins.y, wc.y)
            mins.z = min(mins.z, wc.z)
            maxs.x = max(maxs.x, wc.x)
            maxs.y = max(maxs.y, wc.y)
            maxs.z = max(maxs.z, wc.z)
    return mins, maxs


def _point_camera_at(cam_obj, pos, target):
    forward = (target - pos).normalized()
    world_up = Vector((0.0, 0.0, 1.0))
    if abs(forward.dot(world_up)) > 0.995:
        world_up = Vector((0.0, 1.0, 0.0))
    right = forward.cross(world_up).normalized()
    cam_up = right.cross(forward).normalized()
    rot_mat = Matrix((
        (right.x, cam_up.x, -forward.x),
        (right.y, cam_up.y, -forward.y),
        (right.z, cam_up.z, -forward.z),
    ))
    cam_obj.location = pos
    cam_obj.rotation_euler = rot_mat.to_euler()
    return right, cam_up, forward


def _add_area_light(name, pos, target, size, color, energy):
    ldata = bpy.data.lights.new(name, type="AREA")
    ldata.shape = "RECTANGLE"
    ldata.size = size
    ldata.size_y = size * 0.78
    ldata.color = color
    ldata.energy = energy
    lobj = bpy.data.objects.new(name, ldata)
    bpy.context.scene.collection.objects.link(lobj)
    _point_camera_at(lobj, pos, target)
    return lobj


def _fit_camera_distance(objs, center, right, cam_up, forward, lens_mm, sensor_w, margin):
    half_fov = math.atan((sensor_w * 0.5) / lens_mm)
    tan_half = math.tan(half_fov)
    fill = max(0.25, 1.0 - 2.0 * margin)
    min_dist = 0.1
    for obj in objs:
        mw = obj.matrix_world
        verts = obj.data.vertices
        step = max(1, len(verts) // 2500)
        for idx in range(0, len(verts), step):
            rel = (mw @ verts[idx].co) - center
            x_c = abs(rel.dot(right))
            y_c = abs(rel.dot(cam_up))
            z_c = rel.dot(-forward)  # > 0 means closer to camera than center
            req_x = (x_c / (fill * tan_half)) + z_c
            req_y = (y_c / (fill * tan_half)) + z_c
            if req_x > min_dist:
                min_dist = req_x
            if req_y > min_dist:
                min_dist = req_y
    return min_dist


def _render_job(job, base_dir):
    _clear_scene()
    scene = bpy.context.scene

    size = int(job.get("size", 640))
    samples = int(job.get("samples", 64))
    az_deg = float(job.get("az_deg", -35.0))
    el_deg = float(job.get("el_deg", 28.0))
    lens_mm = float(job.get("lens_mm", 55.0))
    margin = float(job.get("margin", 0.11))
    ground_assembly = bool(job.get("ground_assembly", True))
    target_offset = Vector(job.get("target_offset", [0.0, 0.0, 0.0]))
    out_path = job["output"]
    if not os.path.isabs(out_path):
        out_path = os.path.normpath(os.path.join(base_dir, out_path))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    # Render settings: Cycles CPU + OpenImageDenoise + AgX
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 4

    scene.render.resolution_x = size
    scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = float(job.get("exposure", 0.0))

    # Neutral bright studio world
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.78, 0.78, 0.80, 1.0)
    bg.inputs["Strength"].default_value = 0.72

    imported_objs = []
    mat_cache = {}

    for spec in job["objects"]:
        stl_path = spec["stl"]
        if not os.path.isabs(stl_path):
            stl_path = os.path.normpath(os.path.join(base_dir, stl_path))
        if not os.path.exists(stl_path):
            raise FileNotFoundError(f"STL not found: {stl_path}")

        before = set(bpy.data.objects)
        bpy.ops.wm.stl_import(filepath=stl_path)
        new_objs = list(set(bpy.data.objects) - before)
        if not new_objs:
            raise RuntimeError(f"Failed to import STL: {stl_path}")
        obj = new_objs[0]

        if spec.get("mirror_x", False):
            obj.scale.x *= -1.0
        scale = spec.get("scale", [1.0, 1.0, 1.0])
        obj.scale = (obj.scale.x * scale[0], obj.scale.y * scale[1], obj.scale.z * scale[2])

        rot_deg = spec.get("rot_xyz_deg", [0.0, 0.0, 0.0])
        obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        obj.location = Vector(spec.get("loc", [0.0, 0.0, 0.0]))

        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        if spec.get("mirror_x", False):
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.mesh.normals_make_consistent(inside=False)
            bpy.ops.object.mode_set(mode="OBJECT")
        else:
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

        if spec.get("ground_z", False):
            mn_o, _ = _world_bbox([obj])
            obj.location.z -= mn_o.z

        # Smooth shading + Edge Split (Blender 4.5 compatible)
        smooth_deg = float(spec.get("smooth_angle_deg", 35.0))
        if smooth_deg > 0.0:
            bpy.ops.object.shade_smooth()
            es = obj.modifiers.new("EdgeSplit", type="EDGE_SPLIT")
            es.use_edge_angle = True
            es.split_angle = math.radians(smooth_deg)
            es.use_edge_sharp = False

        mn_o, mx_o = _world_bbox([obj])
        obj_span = max((mx_o - mn_o).length, 10.0)
        mat = _get_material(spec.get("material", "petg_slate"), mat_cache, obj_span=obj_span)
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        imported_objs.append(obj)

    if ground_assembly and imported_objs:
        mn_a, _ = _world_bbox(imported_objs)
        shift_z = -mn_a.z
        for obj in imported_objs:
            obj.location.z += shift_z

    bpy.context.view_layer.update()
    mn, mx = _world_bbox(imported_objs)
    center = (mn + mx) * 0.5 + target_offset
    diag = max((mx - mn).length, 10.0)
    radius = diag * 0.5

    # Seamless matte studio floor at Z = 0 (oversized to eliminate visible horizon band)
    bpy.ops.mesh.primitive_plane_add(size=max(diag * 80.0, 8000.0), location=(center.x, center.y, 0.0))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    floor_mat = bpy.data.materials.new("StudioFloorMat")
    floor_mat.use_nodes = True
    f_bsdf = floor_mat.node_tree.nodes.get("Principled BSDF")
    f_bsdf.inputs["Base Color"].default_value = (0.71, 0.71, 0.73, 1.0)
    f_bsdf.inputs["Roughness"].default_value = 0.88
    f_bsdf.inputs["Specular IOR Level"].default_value = 0.12
    floor.data.materials.append(floor_mat)

    # Camera placement using exact orthonormal look-at + projected bounding fit
    sensor_w = 36.0
    cam_data = bpy.data.cameras.new("HeroCam")
    cam_data.lens = lens_mm
    cam_data.sensor_width = sensor_w
    cam_data.clip_start = max(0.5, diag * 0.002)
    cam_data.clip_end = max(20000.0, diag * 200.0)
    cam_obj = bpy.data.objects.new("HeroCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    az = math.radians(az_deg)
    el = math.radians(el_deg)
    # Direction from target to camera (az=0 -> -Y front, az=-35 -> front-left/right 3/4)
    cam_dir = Vector((
        math.sin(az) * math.cos(el),
        -math.cos(az) * math.cos(el),
        math.sin(el),
    )).normalized()

    approx_pos = center + cam_dir * (diag * 2.5)
    right, cam_up, forward = _point_camera_at(cam_obj, approx_pos, center)
    dist = _fit_camera_distance(imported_objs, center, right, cam_up, forward, lens_mm, sensor_w, margin)
    _point_camera_at(cam_obj, center + cam_dir * dist, center)

    # Auto-scaled 3-point softbox AREA lighting (energy scales with R^2)
    def _light_pos(d_az_deg, l_el_deg, mult):
        la = az + math.radians(d_az_deg)
        le = math.radians(l_el_deg)
        v = Vector((
            math.sin(la) * math.cos(le),
            -math.cos(la) * math.cos(le),
            math.sin(le),
        )).normalized()
        return center + v * (radius * mult)

    base_energy = 110.0 * (radius * radius)
    _add_area_light("KeyLight", _light_pos(-40.0, 52.0, 3.5), center, radius * 2.8, (1.0, 0.985, 0.96), base_energy)
    _add_area_light("FillLight", _light_pos(55.0, 28.0, 3.8), center, radius * 3.4, (0.94, 0.97, 1.0), base_energy * 0.36)
    _add_area_light("RimLight", _light_pos(160.0, 48.0, 3.5), center, radius * 2.6, (1.0, 1.0, 1.0), base_energy * 0.42)

    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"[render_studio_hero] wrote {out_path} ({size}x{size}, {samples} spp, diag={diag:.1f})")


def main():
    if "--" not in sys.argv:
        raise SystemExit("Usage: blender --background --python render_studio_hero.py -- <manifest.json>")
    manifest_path = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
    base_dir = os.path.dirname(manifest_path)
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    jobs = data if isinstance(data, list) else [data]
    for job in jobs:
        _render_job(job, base_dir)
    print(f"[render_studio_hero] completed {len(jobs)} render job(s)")


if __name__ == "__main__":
    main()
