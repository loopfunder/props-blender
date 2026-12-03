"""Seed k003: Terrazzo and Copper Street Planter (standard, 2.35 m tall).

Fluted bevelled octagonal stone planter basin collared with spun bronze relief
bands, holding a sculpted multi-branch street olive tree with layered foliage
clusters and river-stone mulch bed.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import bmesh
import bpy
from mathutils import Vector
from export_part import clear_scene, export_bundle, make_pbr_material
from arch_helpers import (
    add_lathe_profile,
    add_radial_array,
    add_tube_curve,
    link_mesh,
)


def add_foliage_cluster(name, center, radii, mat, subdiv=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    for v in bm.verts:
        # Subtle organic undulation so canopy reads as real foliage, not smooth billiard balls
        wobble = 1.0 + 0.10 * math.sin(v.co.x * 5.0 + v.co.y * 4.0) * math.cos(v.co.z * 5.0)
        v.co.x *= radii[0] * wobble
        v.co.y *= radii[1] * wobble
        v.co.z *= radii[2] * wobble
    return link_mesh(name, bm, mat, location=center)


def build():
    clear_scene()

    terrazzo = make_pbr_material("WarmTerrazzo", (0.78, 0.74, 0.67), metallic=0.0, roughness=0.72)
    bronze = make_pbr_material("PlanterCopperBand", (0.64, 0.44, 0.25), metallic=0.88, roughness=0.34)
    soil = make_pbr_material("RiverMulchBed", (0.28, 0.24, 0.20), metallic=0.0, roughness=0.90)
    bark = make_pbr_material("OliveBark", (0.34, 0.27, 0.21), metallic=0.0, roughness=0.88)
    leaf_dark = make_pbr_material("OliveLeafDeep", (0.20, 0.34, 0.21), metallic=0.0, roughness=0.74)
    leaf_silver = make_pbr_material("OliveLeafSage", (0.32, 0.44, 0.30), metallic=0.0, roughness=0.72)

    # 1. Stepped octagonal-fluted terrazzo basin (Z = 0.0 .. 0.86 m)
    basin_profile = [
        (0.0, 0.0),
        (0.62, 0.0),
        (0.62, 0.08),
        (0.56, 0.12),
        (0.58, 0.20),
        (0.64, 0.42),
        (0.70, 0.66),
        (0.76, 0.74),
        (0.78, 0.82),
        (0.74, 0.86),
        (0.64, 0.86),
        (0.62, 0.74),
        (0.0, 0.74),
    ]
    add_lathe_profile("TerrazzoBasin", basin_profile, terrazzo, steps=24)

    # 16 vertical stone flutes curving along the outer basin wall
    flute = add_tube_curve(
        "BasinFlute",
        [(0.57, 0.0, 0.14), (0.635, 0.0, 0.42), (0.70, 0.0, 0.68)],
        terrazzo,
        bevel_depth=0.036,
        resolution=6,
        bevel_res=2,
    )
    add_radial_array(flute, 16)

    # Two spun bronze collar bands + four curved bronze lifting rings
    for bz, br in ((0.18, 0.59), (0.76, 0.765)):
        add_lathe_profile(
            f"CopperCollar_{int(bz*100)}",
            [(br - 0.03, bz - 0.025), (br + 0.018, bz - 0.02), (br + 0.024, bz), (br + 0.018, bz + 0.02), (br - 0.03, bz + 0.025)],
            bronze,
            steps=28,
        )
    ring = add_tube_curve(
        "CopperHandle",
        [(0.62, -0.06, 0.62), (0.75, -0.08, 0.56), (0.76, 0.0, 0.50), (0.75, 0.08, 0.56), (0.62, 0.06, 0.62)],
        bronze,
        bevel_depth=0.016,
        resolution=6,
        bevel_res=2,
    )
    add_radial_array(ring, 4)

    # Mounded river-stone soil bed
    add_lathe_profile(
        "SoilMound",
        [(0.0, 0.80), (0.28, 0.79), (0.50, 0.76), (0.64, 0.73)],
        soil,
        steps=20,
    )

    # 2. Gnarled curved main trunk + 5 spreading primary olive branches
    add_tube_curve(
        "MainTrunk",
        [(0.0, 0.0, 0.70), (0.03, -0.02, 1.05), (-0.02, 0.03, 1.38), (0.01, 0.01, 1.62)],
        bark,
        bevel_depth=0.075,
        resolution=8,
        bevel_res=3,
    )
    branches = [
        [(0.0, 0.0, 1.32), (0.18, 0.14, 1.58), (0.36, 0.24, 1.82)],
        [(0.0, 0.0, 1.36), (-0.22, 0.12, 1.64), (-0.42, 0.18, 1.86)],
        [(0.0, 0.0, 1.40), (0.08, -0.22, 1.66), (0.18, -0.40, 1.92)],
        [(0.0, 0.0, 1.44), (-0.16, -0.18, 1.72), (-0.30, -0.32, 1.96)],
        [(0.0, 0.0, 1.52), (0.04, 0.05, 1.84), (-0.04, 0.02, 2.12)],
    ]
    for i, pts in enumerate(branches):
        add_tube_curve(f"Branch_{i}", pts, bark, bevel_depth=0.036, resolution=6, bevel_res=3)

    # 3. Layered sculptural olive canopy clusters (seeded cleanly onto branch tips)
    clusters = [
        ((0.36, 0.24, 1.90), (0.34, 0.30, 0.24), leaf_dark),
        ((-0.40, 0.18, 1.92), (0.35, 0.31, 0.25), leaf_silver),
        ((0.18, -0.38, 1.96), (0.33, 0.30, 0.24), leaf_dark),
        ((-0.28, -0.30, 2.00), (0.32, 0.28, 0.23), leaf_silver),
        ((0.0, 0.04, 2.16), (0.42, 0.38, 0.27), leaf_silver),
        ((0.20, 0.02, 2.04), (0.30, 0.26, 0.22), leaf_dark),
        ((-0.18, 0.06, 2.08), (0.28, 0.26, 0.20), leaf_dark),
    ]
    for i, (ctr, rad, mat) in enumerate(clusters):
        add_foliage_cluster(f"OliveCanopy_{i}", ctr, rad, mat, subdiv=2)

    export_bundle(
        slot_id="k003",
        title="Terrazzo and Copper Street Planter",
        note="Fluted terrazzo basin with spun copper bands and handles holding a multi-branch olive tree with sculpted foliage clusters.",
        licence="CC-BY-4.0",
    )


if __name__ == "__main__":
    build()
