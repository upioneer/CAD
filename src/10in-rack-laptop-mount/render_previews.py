#!/usr/bin/env python3
"""
Blender 4.5 Cycles comparison & close-up renderer for 10in-rack-laptop-mount.
Produces:
  previews/option_a_vs_b_comparison.png  (1280x640 side-by-side Option A vs B on rack top w/ ThinkPad ghost)
  previews/detail_angles.png             (1280x640 flying-buttress underside + M4 slot/flex finger macro)

Usage:
  "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --background --python src/10in-rack-laptop-mount/render_previews.py
"""

import math
import os
import sys

import bpy
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS = os.path.join(HERE, "exports")
PREVIEWS = os.path.join(HERE, "previews")
os.makedirs(PREVIEWS, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_world_and_render(res_x=640, res_y=640, samples=48):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.88, 0.90, 1.0)
    bg.inputs["Strength"].default_value = 0.72


def make_mat(name, rgb, rough=0.35, metal=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if alpha < 1.0 and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    return mat


def add_floor_and_lights(span=380.0, z_floor=0.0):
    bpy.ops.mesh.primitive_plane_add(size=span * 8.0, location=(0, 0, z_floor - 0.1))
    floor = bpy.context.active_object
    floor.data.materials.append(make_mat("Floor", (0.91, 0.92, 0.935), rough=0.82))

    def area_light(name, loc, target, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = Vector(loc)
        direction = Vector(target) - lo.location
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    area_light("Key", (span * 0.9, -span * 1.1, span * 1.35), (0, 0, 15), energy=span * span * 2.1, size=span * 0.9, color=(1.0, 0.98, 0.95))
    area_light("Fill", (-span * 1.2, -span * 0.6, span * 0.85), (0, 0, 15), energy=span * span * 0.95, size=span * 1.2, color=(0.91, 0.95, 1.0))
    area_light("Rim", (-span * 0.4, span * 1.25, span * 1.05), (0, 0, 15), energy=span * span * 1.2, size=span * 1.0, color=(0.97, 0.98, 1.0))


def import_stl(path, mat, loc=(0, 0, 0), rot_deg=(0, 0, 0)):
    if hasattr(bpy.ops.wm, "stl_import"):
        bpy.ops.wm.stl_import(filepath=path)
    else:
        bpy.ops.import_mesh.stl(filepath=path)
    obj = bpy.context.active_object
    obj.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
    obj.location = Vector(loc)
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    # Crisp auto-smooth look
    bpy.ops.object.shade_flat()
    return obj


def add_box(name, size_xyz, center_xyz, mat, rot_deg=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center_xyz)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size_xyz
    obj.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
    obj.data.materials.append(mat)
    return obj


def point_camera(loc, target, lens=52.0):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.clip_end = 5000.0
    co = bpy.data.objects.new("Cam", cd)
    bpy.context.collection.objects.link(co)
    co.location = Vector(loc)
    direction = Vector(target) - co.location
    co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co


def render_to(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def add_rack_and_laptop_context(show_open_lid=False):
    mat_rack = make_mat("RackMetal", (0.09, 0.10, 0.12), rough=0.42, metal=0.65)
    mat_fan = make_mat("FanRing", (0.05, 0.45, 0.48), rough=0.35, metal=0.2)
    mat_lap = make_mat("ThinkPad", (0.14, 0.15, 0.17), rough=0.42, metal=0.15, alpha=0.82)
    mat_lid = make_mat("ThinkPadLid", (0.16, 0.17, 0.20), rough=0.38, metal=0.2, alpha=0.52)

    # Tecmojo 10" 12U top deck
    add_box("RackTop", (280.0, 200.0, 12.0), (0.0, 0.0, -6.0), mat_rack)
    # Dual subtle fan glow discs underneath top plate
    for fx in (-58.0, 58.0):
        bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=44.0, depth=2.0, location=(fx, 0.0, -0.8))
        f = bpy.context.active_object
        f.data.materials.append(mat_fan)

    # Closed ThinkPad base deck (Z = 15.0..26.5)
    add_box("T14Base", (317.7, 226.9, 11.5), (0.0, 0.0, 20.75), mat_lap)
    if show_open_lid:
        # Open lid at 112 deg around rear hinge (Y=+110, Z=27.0)
        ang = math.radians(112.0)
        hinge = Vector((0.0, 110.0, 27.0))
        half_d = 113.45
        # Direction from hinge toward tip when open at 112 deg from closed (-Y)
        cy = hinge.y - half_d * math.cos(ang)
        cz = hinge.z + half_d * math.sin(ang)
        lid = add_box("T14LidOpen", (317.7, 226.9, 6.0), (0.0, cy, cz), mat_lid, rot_deg=(-112.0, 0.0, 0.0))
        return lid
    else:
        return add_box("T14LidClosed", (317.7, 226.9, 6.4), (0.0, 0.0, 29.7), mat_lid)


def main():
    tmp_a = os.path.join(PREVIEWS, "_tmp_optA.png")
    tmp_b = os.path.join(PREVIEWS, "_tmp_optB.png")
    tmp_d1 = os.path.join(PREVIEWS, "_tmp_det1.png")
    tmp_d2 = os.path.join(PREVIEWS, "_tmp_det2.png")
    p_ll = os.path.join(PREVIEWS, "_tmp_latch_l.stl")
    p_lr = os.path.join(PREVIEWS, "_tmp_latch_r.stl")

    # 1. Option A assembly render (open lid showing 100% free clearance)
    clear_scene()
    setup_world_and_render(640, 640, samples=44)
    add_floor_and_lights(span=380.0, z_floor=-12.0)
    m_slate = make_mat("PETG_Slate", (0.14, 0.22, 0.30), rough=0.34)
    m_teal = make_mat("PETG_Teal", (0.07, 0.50, 0.52), rough=0.30)
    import_stl(os.path.join(EXPORTS, "rack_laptop_optA_left.stl"), m_slate)
    import_stl(os.path.join(EXPORTS, "rack_laptop_optA_right.stl"), m_slate)
    for sx in (-127.0, +127.0):
        for sy in (-65.5, +65.5):
            import_stl(os.path.join(EXPORTS, "rack_laptop_m4_washer.stl"), m_teal, loc=(sx, sy, 6.0))
    add_rack_and_laptop_context(show_open_lid=True)
    point_camera((-370.0, -455.0, 260.0), (0.0, 20.0, 72.0), lens=40.0)
    render_to(tmp_a)

    # 2. Option B assembly render (closed lid + quick-flip locking arms engaged)
    clear_scene()
    setup_world_and_render(640, 640, samples=44)
    add_floor_and_lights(span=380.0, z_floor=-12.0)
    m_plum = make_mat("PETG_Plum", (0.36, 0.19, 0.33), rough=0.34)
    m_teal = make_mat("PETG_Teal", (0.07, 0.50, 0.52), rough=0.30)
    import_stl(os.path.join(EXPORTS, "rack_laptop_optB_left.stl"), m_plum)
    import_stl(os.path.join(EXPORTS, "rack_laptop_optB_right.stl"), m_plum)
    import_stl(p_ll, m_teal)
    import_stl(p_lr, m_teal)
    for sx in (-127.0, +127.0):
        for sy in (-65.5, +65.5):
            import_stl(os.path.join(EXPORTS, "rack_laptop_m4_washer.stl"), m_teal, loc=(sx, sy, 6.0))
    add_rack_and_laptop_context(show_open_lid=False)
    point_camera((-310.0, -340.0, 175.0), (0.0, 0.0, 18.0), lens=44.0)
    render_to(tmp_b)

    # 3. Detail 1: Inner-side 3/4 view showing 80% Alien Meter flying-buttress cathedral arches
    clear_scene()
    setup_world_and_render(640, 640, samples=48)
    add_floor_and_lights(span=280.0, z_floor=0.0)
    m_slate = make_mat("PETG_Slate", (0.14, 0.22, 0.30), rough=0.33)
    m_teal = make_mat("PETG_Teal", (0.07, 0.50, 0.52), rough=0.30)
    import_stl(os.path.join(EXPORTS, "rack_laptop_optA_left.stl"), m_slate)
    for sy in (-65.5, +65.5):
        import_stl(os.path.join(EXPORTS, "rack_laptop_m4_washer.stl"), m_teal, loc=(-127.0, sy, 6.0))
    point_camera((-15.0, -140.0, 88.0), (-138.0, 0.0, 8.0), lens=46.0)
    render_to(tmp_d1)

    # 4. Detail 2: Macro top-corner view showing slotted M4 pocket, silicone pad & flex finger
    clear_scene()
    setup_world_and_render(640, 640, samples=48)
    add_floor_and_lights(span=220.0, z_floor=0.0)
    m_slate = make_mat("PETG_Slate", (0.14, 0.22, 0.30), rough=0.33)
    m_teal = make_mat("PETG_Teal", (0.07, 0.50, 0.52), rough=0.30)
    import_stl(os.path.join(EXPORTS, "rack_laptop_optA_left.stl"), m_slate)
    import_stl(os.path.join(EXPORTS, "rack_laptop_m4_washer.stl"), m_teal, loc=(-127.0, -65.5, 6.0))
    point_camera((-225.0, -175.0, 118.0), (-142.0, -86.0, 12.0), lens=58.0)
    render_to(tmp_d2)
    print("[render_previews] Rendered 4 raw Blender frames.")


if __name__ == "__main__":
    main()
