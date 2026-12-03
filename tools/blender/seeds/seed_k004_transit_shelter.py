"""Seed k004: Curved-Roof Transit Shelter (showcase, 3.8 m wide x 3.0 m tall).

Architectural steel-and-glass transit shelter with swept curved cast-iron roof ribs,
arched skylight canopy, granite curb plinth, rear glazed windbreak bays, integrated
slatted oak waiting bench, and an illuminated brass route-map vitrine.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import bmesh
import bpy
from export_part import clear_scene, export_bundle, make_pbr_material
from arch_helpers import (
    add_beveled_box,
    add_cylinder,
    add_lathe_profile,
    add_tube_curve,
    link_mesh,
)


def add_curved_canopy_sheet(name, width, y_pts, z_pts, thick, mat):
    """Build a solid curved vaulted glass canopy roof sheet spanning X in [-width/2, width/2]."""
    bm = bmesh.new()
    hx = width * 0.5
    n = len(y_pts)
    x_segs = 10
    top_grid = []
    bot_grid = []
    for ix in range(x_segs + 1):
        x = -hx + width * (ix / x_segs)
        t_row, b_row = [], []
        for i in range(n):
            t_row.append(bm.verts.new((x, y_pts[i], z_pts[i] + thick * 0.5)))
            b_row.append(bm.verts.new((x, y_pts[i], z_pts[i] - thick * 0.5)))
        top_grid.append(t_row)
        bot_grid.append(b_row)

    for ix in range(x_segs):
        for i in range(n - 1):
            bm.faces.new((top_grid[ix][i], top_grid[ix + 1][i], top_grid[ix + 1][i + 1], top_grid[ix][i + 1]))
            bm.faces.new((bot_grid[ix][i + 1], bot_grid[ix + 1][i + 1], bot_grid[ix + 1][i], bot_grid[ix][i]))
    # Side and end caps
    for i in range(n - 1):
        bm.faces.new((bot_grid[0][i], top_grid[0][i], top_grid[0][i + 1], bot_grid[0][i + 1]))
        bm.faces.new((top_grid[-1][i], bot_grid[-1][i], bot_grid[-1][i + 1], top_grid[-1][i + 1]))
    for ix in range(x_segs):
        bm.faces.new((top_grid[ix][0], bot_grid[ix][0], bot_grid[ix + 1][0], top_grid[ix + 1][0]))
        bm.faces.new((bot_grid[ix][-1], top_grid[ix][-1], top_grid[ix + 1][-1], bot_grid[ix + 1][-1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return link_mesh(name, bm, mat)


def build():
    clear_scene()

    granite = make_pbr_material("ShelterGranite", (0.64, 0.61, 0.56), metallic=0.0, roughness=0.80)
    iron = make_pbr_material("ShelterIron", (0.14, 0.18, 0.19), metallic=0.86, roughness=0.36)
    brass = make_pbr_material("ShelterBrass", (0.72, 0.56, 0.26), metallic=0.90, roughness=0.28)
    oak = make_pbr_material("ShelterBenchOak", (0.56, 0.38, 0.21), metallic=0.0, roughness=0.60)
    glass = make_pbr_material("CanopyTintedGlass", (0.32, 0.48, 0.52), metallic=0.12, roughness=0.08, alpha=0.58)
    map_glow = make_pbr_material(
        "RouteMapGlow",
        (0.98, 0.93, 0.80),
        metallic=0.0,
        roughness=0.22,
        emission_color=(1.0, 0.90, 0.68),
        emission_strength=1.8,
    )

    # 1. Bevelled granite sidewalk platform slab (Z = 0.0 .. 0.08 m)
    add_beveled_box("ShelterPlinth", (0.0, 0.0, 0.04), (3.85, 1.85, 0.08), granite, bevel_width=0.025, segments=2)

    # 2. Four fluted cast-iron rear & side columns + arched roof ribs
    col_xs = (-1.68, -0.56, 0.56, 1.68)
    for i, cx in enumerate(col_xs):
        add_lathe_profile(
            f"RearColumn_{i}",
            [(0.0, 0.06), (0.12, 0.06), (0.11, 0.18), (0.075, 0.26), (0.066, 2.38), (0.10, 2.48), (0.082, 2.54), (0.0, 2.54)],
            iron,
            steps=32,
            location=(cx, 0.62, 0.0),
        )
        # Curved overhanging canopy roof rib sweeping forward from rear column
        add_tube_curve(
            f"CanopyRib_{i}",
            [
                (cx, 0.78, 2.40),
                (cx, 0.62, 2.58),
                (cx, 0.20, 2.86),
                (cx, -0.35, 2.94),
                (cx, -0.84, 2.74),
            ],
            iron,
            bevel_depth=0.044,
            resolution=14,
            bevel_res=6,
        )
        # Decorative curved brass knee brace + inner scroll ring under each rib
        add_tube_curve(
            f"KneeBrace_{i}",
            [
                (cx, 0.62, 1.98),
                (cx, 0.42, 2.38),
                (cx, 0.06, 2.76),
                (cx, -0.40, 2.86),
            ],
            brass,
            bevel_depth=0.024,
            resolution=12,
            bevel_res=5,
        )
        add_tube_curve(
            f"BraceScrollRing_{i}",
            [
                (cx, 0.52, 2.32),
                (cx, 0.34, 2.56),
                (cx, 0.14, 2.56),
                (cx, 0.28, 2.34),
                (cx, 0.52, 2.32),
            ],
            brass,
            bevel_depth=0.015,
            resolution=8,
            bevel_res=4,
        )

    # Longitudinal front, ridge, and rear steel purlin beams + decorative brass gutter bead
    for py, pz in ((0.76, 2.42), (0.44, 2.72), (0.12, 2.88), (-0.22, 2.94), (-0.54, 2.88), (-0.82, 2.74)):
        add_cylinder(f"CanopyPurlin_{int((py+2)*100)}", (0.0, py, pz), 0.030, 0.030, 3.72, 24, iron, rot=(0.0, math.pi * 0.5, 0.0))

    # Curved vaulted glass canopy sheet seated across ribs
    canopy_ys = [0.76, 0.58, 0.30, 0.0, -0.32, -0.60, -0.82]
    canopy_zs = [2.44, 2.63, 2.83, 2.93, 2.95, 2.86, 2.76]
    add_curved_canopy_sheet("VaultedGlassRoof", 3.64, canopy_ys, canopy_zs, 0.028, glass)

    # Rear glazed windbreak bays + horizontal iron rails + brass finials
    for hz in (0.28, 2.30):
        add_beveled_box(f"RearRail_{int(hz*100)}", (0.0, 0.62, hz), (3.44, 0.075, 0.065), iron, bevel_width=0.012, segments=2)
    for bx in (-1.12, 0.0, 1.12):
        add_beveled_box(f"RearGlassBay_{int((bx+2)*10)}", (bx, 0.62, 1.29), (1.02, 0.025, 1.96), glass, bevel_width=0.005, segments=1)
        # Decorative scrolled brass cresting under rear top rail
        add_tube_curve(
            f"CrestArch_{int((bx+2)*10)}",
            [(bx - 0.46, 0.62, 2.12), (bx - 0.22, 0.62, 2.26), (bx, 0.62, 2.16), (bx + 0.22, 0.62, 2.26), (bx + 0.46, 0.62, 2.12)],
            brass,
            bevel_depth=0.015,
            resolution=12,
            bevel_res=4,
        )

    # 3. Right-hand Illuminated Route-Map Vitrine Cabinet (X = 1.68 m, Y in [-0.62 .. 0.62])
    add_lathe_profile(
        "FrontRightColumn",
        [(0.0, 0.06), (0.10, 0.06), (0.09, 0.16), (0.064, 0.24), (0.058, 2.52), (0.085, 2.62), (0.065, 2.76), (0.0, 2.76)],
        iron,
        steps=32,
        location=(1.68, -0.62, 0.0),
    )
    add_beveled_box("VitrineFrame", (1.68, 0.0, 1.38), (0.16, 1.18, 1.72), brass, bevel_width=0.024, segments=3)
    add_beveled_box("VitrineGlowMap", (1.68, 0.0, 1.38), (0.18, 1.00, 1.52), map_glow, bevel_width=0.006, segments=1)
    # Connect vitrine cleanly to plinth & rear column
    add_beveled_box("VitrineBaseStand", (1.68, 0.0, 0.30), (0.14, 1.24, 0.48), iron, bevel_width=0.018, segments=2)

    # 4. Integrated Slatted Oak Waiting Bench (X in [-1.45 .. +0.75])
    for idx, bx in enumerate((-1.25, -0.35, 0.55)):
        add_tube_curve(
            f"BenchLeg_{idx}",
            [(bx, 0.60, 0.46), (bx, 0.32, 0.46), (bx, 0.12, 0.44), (bx, 0.10, 0.06)],
            iron,
            bevel_depth=0.024,
            resolution=6,
            bevel_res=3,
        )
    for s in range(4):
        sy = 0.14 + s * 0.115
        add_beveled_box(f"ShelterSeatSlat_{s}", (-0.35, sy, 0.48), (2.10, 0.088, 0.032), oak, bevel_width=0.010, segments=2)
    for b in range(2):
        bz = 0.72 + b * 0.14
        sl = add_beveled_box(f"ShelterBackSlat_{b}", (-0.35, 0.55, bz), (2.10, 0.032, 0.095), oak, bevel_width=0.010, segments=2)
        sl.rotation_euler = (-0.12, 0.0, 0.0)

    # 5. Overhead illuminated shelter strip lamp bar
    add_cylinder("CanopyLampTube", (0.0, 0.08, 2.86), 0.038, 0.038, 2.8, 16, map_glow, rot=(0.0, math.pi * 0.5, 0.0))

    export_bundle(
        slot_id="k004",
        title="Curved-Roof Transit Shelter",
        note="Cast-iron and tinted-glass vaulted transit shelter with curved roof ribs, brass knee braces, slatted oak bench, and illuminated route map vitrine.",
        licence="CC-BY-4.0",
    )


if __name__ == "__main__":
    build()
