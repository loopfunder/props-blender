"""Seed k002: Slatted Oak and Iron Park Bench (starter, 1.95 m wide).

Scrolled cast-iron side leg frames and central armrest (3D Bezier curves) supporting
contoured bevelled white-oak seat and backrest slats with bronze carriage bolts.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from export_part import clear_scene, export_bundle, make_pbr_material
from arch_helpers import add_beveled_box, add_cylinder, add_tube_curve


def build():
    clear_scene()

    oak = make_pbr_material("WeatheredOak", (0.55, 0.36, 0.20), metallic=0.0, roughness=0.62)
    iron = make_pbr_material("BenchCastIron", (0.14, 0.17, 0.16), metallic=0.84, roughness=0.42)
    bronze = make_pbr_material("CarriageBoltBronze", (0.68, 0.52, 0.25), metallic=0.90, roughness=0.28)

    # 3 cast-iron frames at X = -0.82, 0.0, +0.82 m
    for idx, lx in enumerate((-0.82, 0.0, 0.82)):
        # Front-to-back contoured seat + back support rail
        add_tube_curve(
            f"FrameContour_{idx}",
            [
                (lx, -0.26, 0.02),
                (lx, -0.25, 0.24),
                (lx, -0.23, 0.42),
                (lx, -0.05, 0.41),
                (lx, 0.14, 0.42),
                (lx, 0.23, 0.62),
                (lx, 0.29, 0.86),
            ],
            iron,
            bevel_depth=0.024,
            resolution=7,
            bevel_res=3,
        )
        # Rear sweeping leg
        add_tube_curve(
            f"RearLeg_{idx}",
            [
                (lx, 0.25, 0.02),
                (lx, 0.22, 0.22),
                (lx, 0.14, 0.42),
            ],
            iron,
            bevel_depth=0.024,
            resolution=5,
            bevel_res=3,
        )
        # Foot pads seated flat at Z = 0.0 m
        add_beveled_box(f"FrontFoot_{idx}", (lx, -0.26, 0.015), (0.09, 0.12, 0.03), iron, bevel_width=0.008, segments=1)
        add_beveled_box(f"RearFoot_{idx}", (lx, 0.25, 0.015), (0.09, 0.12, 0.03), iron, bevel_width=0.008, segments=1)

        # Curved decorative under-seat S-scroll brace
        add_tube_curve(
            f"ScrollBrace_{idx}",
            [
                (lx, -0.23, 0.22),
                (lx, -0.08, 0.31),
                (lx, 0.08, 0.22),
                (lx, 0.21, 0.28),
            ],
            iron,
            bevel_depth=0.014,
            resolution=6,
            bevel_res=2,
        )

        # Curved armrest loop on outer ends and center
        add_tube_curve(
            f"Armrest_{idx}",
            [
                (lx, -0.23, 0.42),
                (lx, -0.25, 0.56),
                (lx, -0.18, 0.62),
                (lx, 0.04, 0.61),
                (lx, 0.22, 0.61),
            ],
            iron,
            bevel_depth=0.018,
            resolution=6,
            bevel_res=3,
        )

    # Lower cast-iron stretcher tie rod joining all 3 scroll frames cleanly
    add_cylinder("LowerTieRod", (0.0, 0.0, 0.255), 0.018, 0.018, 1.68, 12, iron, rot=(0.0, math.pi * 0.5, 0.0))

    # Contoured white-oak seat slats (5 slats) + backrest slats (4 slats)
    seat_slats = [
        (-0.22, 0.445, 0.14),
        (-0.12, 0.432, 0.05),
        (-0.02, 0.425, -0.02),
        (0.08, 0.432, -0.08),
        (0.16, 0.455, -0.24),
    ]
    for i, (sy, sz, tilt) in enumerate(seat_slats):
        s = add_beveled_box(f"SeatSlat_{i}", (0.0, sy, sz), (1.92, 0.082, 0.030), oak, bevel_width=0.009, segments=2)
        s.rotation_euler = (tilt, 0.0, 0.0)
        for lx in (-0.82, 0.0, 0.82):
            add_cylinder(f"SeatBolt_{i}_{int(lx*10)}", (lx, sy, sz + 0.016), 0.009, 0.009, 0.014, 8, bronze)

    back_slats = [
        (0.205, 0.57, 1.24),
        (0.238, 0.67, 1.27),
        (0.268, 0.77, 1.30),
        (0.295, 0.87, 1.32),
    ]
    for i, (by, bz, tilt) in enumerate(back_slats):
        s = add_beveled_box(f"BackSlat_{i}", (0.0, by, bz), (1.92, 0.086, 0.028), oak, bevel_width=0.009, segments=2)
        s.rotation_euler = (tilt, 0.0, 0.0)
        for lx in (-0.82, 0.0, 0.82):
            add_cylinder(f"BackBolt_{i}_{int(lx*10)}", (lx, by - 0.014, bz), 0.009, 0.009, 0.014, 8, bronze, rot=(math.pi * 0.5, 0, 0))

    export_bundle(
        slot_id="k002",
        title="Slatted Oak and Iron Park Bench",
        note="Contoured public park bench with scrolled cast-iron side frames, central armrest, bevelled white-oak slats, and bronze carriage bolts.",
        licence="CC-BY-4.0",
    )


if __name__ == "__main__":
    build()
