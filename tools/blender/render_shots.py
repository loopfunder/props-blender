"""Headless Blender 5.3 Cycles (Metal GPU) renderer for Prop Kit in Blender.

Imports the actual embedded glTF bundles under parts/<id>/part.gltf and renders:
  - shots/parts/<id>.jpg       (960x720 studio 3/4 portrait per seed prop)
  - shots/turntables/<id>.mp4  (4.0 s @ 24 fps, 720x540 smooth 360-degree turntable clip per seed)
  - shots/world.jpg            (1600x900 shared sunlit market street with all placed seed props)
  - shots/world-mobile.jpg     (800x1000 phone vertical hero shot)
"""
import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
PARTS_DIR = ROOT / "parts"
SHOTS_DIR = ROOT / "shots"
PART_SHOTS_DIR = SHOTS_DIR / "parts"
TURNTABLE_DIR = SHOTS_DIR / "turntables"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def gltf_to_blender(x: float, y: float, z: float):
    return (x, -z, y)


def configure_cycles(scene, width, height, samples=44, quality=92):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.refresh_devices()
    gpu_found = False
    for dev in prefs.devices:
        if dev.type == "METAL":
            dev.use = True
            gpu_found = True
        else:
            dev.use = False
    scene.cycles.device = "GPU" if gpu_found else "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = quality
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.08


def setup_sky(scene, warm_horizon=(0.94, 0.84, 0.72), zenith=(0.30, 0.50, 0.76), strength=0.95):
    world = bpy.data.worlds.new("PropSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    neg = nt.nodes.new("ShaderNodeMath")
    neg.operation = "MULTIPLY"
    neg.inputs[1].default_value = -1.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*warm_horizon, 1.0)
    ramp.color_ramp.elements[1].position = 0.55
    ramp.color_ramp.elements[1].color = (*zenith, 1.0)
    nt.links.new(geom.outputs["Incoming"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], neg.inputs[0])
    nt.links.new(neg.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_sun(name, energy, rot_deg, angle_deg=2.0, color=(1.0, 0.93, 0.82)):
    ld = bpy.data.lights.new(name=name, type="SUN")
    ld.energy = energy
    ld.angle = math.radians(angle_deg)
    ld.color = color
    obj = bpy.data.objects.new(name, ld)
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    bpy.context.collection.objects.link(obj)
    return obj


def make_mat(name, color, roughness=0.80, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def make_cobble_material():
    mat = bpy.data.materials.new("MarketStoneCobble")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.84
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Color1"].default_value = (0.76, 0.71, 0.63, 1.0)
    brick.inputs["Color2"].default_value = (0.67, 0.62, 0.55, 1.0)
    brick.inputs["Mortar"].default_value = (0.48, 0.45, 0.40, 1.0)
    brick.inputs["Scale"].default_value = 3.2
    brick.inputs["Mortar Size"].default_value = 0.02
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.01
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_box(name, center_b, size_b, mat):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size_b), verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(center_b)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def import_part(gltf_path: Path, offset_gltf=(0.0, 0.0, 0.0), rot_y_deg=0.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(gltf_path))
    added = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in added if o.parent is None]
    pivot = bpy.data.objects.new(f"Pivot_{gltf_path.parent.name}", None)
    pivot.location = Vector(gltf_to_blender(*offset_gltf))
    pivot.rotation_euler = (0.0, 0.0, math.radians(rot_y_deg))
    bpy.context.collection.objects.link(pivot)
    for r in roots:
        r.parent = pivot
    bpy.context.view_layer.update()
    return added, pivot


def world_bounds(objects):
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in objects:
        if obj.type != "MESH":
            continue
        eo = obj.evaluated_get(deps)
        for corner in eo.bound_box:
            w = eo.matrix_world @ Vector(corner)
            mn.x = min(mn.x, w.x)
            mn.y = min(mn.y, w.y)
            mn.z = min(mn.z, w.z)
            mx.x = max(mx.x, w.x)
            mx.y = max(mx.y, w.y)
            mx.z = max(mx.z, w.z)
    return mn, mx


def aim_camera(cam, pos_b, tgt_b):
    cam.location = Vector(pos_b)
    cam.rotation_euler = (Vector(tgt_b) - cam.location).to_track_quat("-Z", "Y").to_euler()


def render_part_still_and_turntable(part_id: str, gltf_path: Path, skip_turntable=False):
    clear_scene()
    scene = bpy.context.scene
    setup_sky(scene, warm_horizon=(0.90, 0.86, 0.80), zenith=(0.68, 0.76, 0.86), strength=0.88)

    objs, pivot = import_part(gltf_path)
    mn, mx = world_bounds(objs)
    center = (mn + mx) * 0.5
    size = mx - mn
    radius = max(size.x, size.y, size.z)

    # Warm paved stone studio disc under the prop
    disc_mat = make_cobble_material()
    floor_mat = make_mat("StudioFloor", (0.83, 0.79, 0.73), roughness=0.90)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=max(1.2, max(size.x, size.y) * 0.85), radius2=max(1.2, max(size.x, size.y) * 0.85), depth=0.06)
    dm = bpy.data.meshes.new("TurntableDisc")
    bm.to_mesh(dm)
    bm.free()
    disc = bpy.data.objects.new("TurntableDisc", dm)
    disc.location = (0.0, 0.0, -0.03)
    disc.data.materials.append(disc_mat)
    bpy.context.collection.objects.link(disc)
    add_box("StudioGround", (0.0, 0.0, -0.18), (60.0, 60.0, 0.24), floor_mat)

    add_sun("KeySun", 4.2, (52, 8, -36), angle_deg=2.2, color=(1.0, 0.94, 0.84))

    cam_data = bpy.data.cameras.new("PropCam")
    cam_data.lens = 45.0
    cam = bpy.data.objects.new("PropCam", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    dist = max(size.z * 1.55, max(size.x, size.y) * 1.65) + 1.05
    tgt = Vector((0.0, 0.0, center.z * 0.98))

    # 1. Studio 3/4 still portrait (960x720)
    configure_cycles(scene, 960, 720, samples=44, quality=92)
    aim_camera(cam, Vector((dist * 0.52, -dist * 0.84, center.z * 0.85 + dist * 0.16)), tgt)
    out_jpg = PART_SHOTS_DIR / f"{part_id}.jpg"
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_jpg)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED PROP STILL: {out_jpg}")

    if skip_turntable:
        return

    # 2. Short 4.0-second 360-degree turntable clip (96 frames @ 24 fps, 720x540)
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return
    fps = 24
    total_frames = 96
    configure_cycles(scene, 720, 540, samples=10, quality=88)
    TURNTABLE_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=TURNTABLE_DIR) as tmp_dir:
        tmp_path = Path(tmp_dir)
        for frame in range(total_frames):
            ang = 2.0 * math.pi * (frame / total_frames) + math.radians(32.0)
            cx = dist * 0.96 * math.sin(ang)
            cy = -dist * 0.96 * math.cos(ang)
            cz = center.z * 0.88 + dist * 0.17
            aim_camera(cam, (cx, cy, cz), tgt)
            scene.render.filepath = str(tmp_path / f"frame_{frame:04d}.jpg")
            bpy.ops.render.render(write_still=True)

        clip_out = TURNTABLE_DIR / f"{part_id}.mp4"
        subprocess.run([
            ffmpeg_bin, "-y", "-framerate", str(fps), "-i", str(tmp_path / "frame_%04d.jpg"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart",
            str(clip_out),
        ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(f"RENDERED TURNTABLE: {clip_out}")


def render_street_hero(index_doc):
    clear_scene()
    scene = bpy.context.scene
    setup_sky(scene, warm_horizon=(0.95, 0.80, 0.64), zenith=(0.24, 0.42, 0.70), strength=0.95)

    cobble = make_cobble_material()
    road_mat = make_mat("MarketLaneStone", (0.34, 0.33, 0.32), roughness=0.86)
    curb_mat = make_mat("GraniteCurb", (0.62, 0.58, 0.52), roughness=0.80)
    facade_warm = make_mat("MarketFacadeWarm", (0.82, 0.75, 0.65), roughness=0.84)
    facade_terra = make_mat("MarketFacadeTerra", (0.72, 0.50, 0.38), roughness=0.84)
    roof_slate = make_mat("MarketSlate", (0.24, 0.28, 0.32), roughness=0.78)
    win_dark = make_mat("ShopGlass", (0.10, 0.14, 0.16), roughness=0.18, metallic=0.18)

    # Shared market street roadway and twin raised granite sidewalks
    add_box("Roadway", (0.0, 0.0, -0.22), (84.0, 5.2, 0.30), road_mat)
    add_box("NorthSidewalk", (0.0, 4.4, -0.10), (84.0, 3.8, 0.20), cobble)
    add_box("SouthSidewalk", (0.0, -4.4, -0.10), (84.0, 3.8, 0.20), cobble)
    add_box("NorthCurb", (0.0, 2.55, -0.09), (84.0, 0.22, 0.22), curb_mat)
    add_box("SouthCurb", (0.0, -2.55, -0.09), (84.0, 0.22, 0.22), curb_mat)

    # Architectural market townhouses framing the north edge and distant end of the lane
    for i, bx in enumerate((-16.0, -8.0, 0.0, 8.0, 16.0, 24.0)):
        mat = facade_warm if i % 2 == 0 else facade_terra
        h = 9.2 + (i % 2) * 1.4
        add_box(f"Townhouse_{i}", (bx, 9.6, h * 0.5), (7.8, 6.4, h), mat)
        add_box(f"TownhouseRoof_{i}", (bx, 9.6, h + 0.3), (8.0, 6.7, 0.6), roof_slate)
        for wx in (-2.2, 0.0, 2.2):
            add_box(f"TownWin_{i}_{wx}", (bx + wx, 6.38, 4.6), (1.1, 0.12, 1.8), win_dark)
            add_box(f"TownWin2_{i}_{wx}", (bx + wx, 6.38, 7.2), (1.1, 0.12, 1.5), win_dark)
    # Warm low carved stone arcade bridge closing the far east end of the market street (opening to the sky)
    add_box("EastBridgeDeck", (28.0, 0.0, 1.45), (3.2, 16.0, 0.45), curb_mat)
    for py in (-7.2, -3.6, 0.0, 3.6, 7.2):
        add_box(f"BridgePier_{py:.1f}", (28.0, py, 0.70), (2.8, 0.9, 1.8), facade_warm)
    add_box("EastParapet", (27.0, 0.0, 2.05), (0.35, 16.0, 0.85), curb_mat)
    add_box("OuterGround", (0.0, 0.0, -0.55), (260.0, 260.0, 0.3), road_mat)

    # Import all placed seed props at their exact street bay positions
    for it in index_doc["items"]:
        if not it["built"]:
            continue
        pos = tuple(it["street_placement"]["position"])
        rot_y = float(it["street_placement"]["rotation_y_deg"])
        import_part(ROOT / it["part"]["gltfUrl"], offset_gltf=pos, rot_y_deg=rot_y)

    add_sun("AfternoonMarketSun", 4.5, (58, 12, -38), angle_deg=1.8, color=(1.0, 0.91, 0.78))

    cam_data = bpy.data.cameras.new("StreetCam")
    cam_data.lens = 28.0
    cam = bpy.data.objects.new("StreetCam", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    # 1600x900 desktop hero shot down the cobbled market lane showing all 5 props cleanly in frame
    configure_cycles(scene, 1600, 900, samples=52, quality=92)
    aim_camera(cam, gltf_to_blender(-15.8, 2.75, 1.15), gltf_to_blender(1.0, 1.65, -0.25))
    world_jpg = SHOTS_DIR / "world.jpg"
    scene.render.filepath = str(world_jpg)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED STREET HERO: {world_jpg}")

    # 800x1000 mobile hero shot
    cam_data.lens = 25.0
    configure_cycles(scene, 800, 1000, samples=44, quality=90)
    aim_camera(cam, gltf_to_blender(-16.2, 2.95, 0.85), gltf_to_blender(0.6, 1.75, -0.15))
    mobile_jpg = SHOTS_DIR / "world-mobile.jpg"
    scene.render.filepath = str(mobile_jpg)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED STREET MOBILE: {mobile_jpg}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--stills-only", action="store_true")
    parser.add_argument("--turntables-only", action="store_true")
    parser.add_argument("--street-only", action="store_true")
    args = parser.parse_args(argv)

    index_doc = json.loads((PARTS_DIR / "index.json").read_text("utf-8"))
    built = [it for it in index_doc["items"] if it["built"]]

    if not args.street_only:
        for it in built:
            render_part_still_and_turntable(it["id"], ROOT / it["part"]["gltfUrl"], skip_turntable=args.stills_only)

    if not args.turntables_only:
        render_street_hero(index_doc)


if __name__ == "__main__":
    main()
