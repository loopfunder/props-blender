"""Seed k001: Cast-Iron Street Lamp (starter, 3.6 m tall).

Lathe-turned fluted cast-iron boulevard post with octagonal plinth, scrolled
ladder-rest crossbar, hexagonal brass-and-glass lantern head, and warm filament core.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from export_part import clear_scene, export_bundle, make_pbr_material
from arch_helpers import (
    add_cylinder,
    add_lathe_profile,
    add_radial_array,
    add_tube_curve,
)


def build():
    clear_scene()

    iron = make_pbr_material("CastIronLamp", (0.14, 0.16, 0.17), metallic=0.86, roughness=0.40)
    brass = make_pbr_material("LampBrassTrim", (0.72, 0.56, 0.26), metallic=0.90, roughness=0.28)
    glass = make_pbr_material("LanternGlass", (0.82, 0.90, 0.92), metallic=0.05, roughness=0.08, alpha=0.55)
    glow = make_pbr_material(
        "FilamentGlow",
        (1.0, 0.90, 0.62),
        metallic=0.0,
        roughness=0.18,
        emission_color=(1.0, 0.84, 0.44),
        emission_strength=3.6,
    )

    # 1. Turned cast-iron pedestal and tapered column (Z = 0.0 .. 2.75 m)
    post_profile = [
        (0.0, 0.0),
        (0.28, 0.0),
        (0.28, 0.08),
        (0.24, 0.12),
        (0.22, 0.48),
        (0.25, 0.54),
        (0.18, 0.62),
        (0.14, 0.78),
        (0.12, 0.92),
        (0.14, 0.98),
        (0.095, 1.06),
        (0.078, 2.48),
        (0.12, 2.58),
        (0.14, 2.66),
        (0.10, 2.72),
        (0.22, 2.82),
        (0.0, 2.82),
    ]
    add_lathe_profile("LampColumn", post_profile, iron, steps=24)

    # 8 fluted ribs around the column shaft
    flute = add_tube_curve(
        "ShaftFlute",
        [(0.092, 0.0, 1.06), (0.084, 0.0, 1.76), (0.078, 0.0, 2.50)],
        iron,
        bevel_depth=0.015,
        resolution=4,
        bevel_res=2,
    )
    add_radial_array(flute, 8)

    # Brass decorative collar rings
    for rz, rr in ((0.55, 0.255), (0.98, 0.142), (2.63, 0.142)):
        add_lathe_profile(
            f"BrassCollar_{int(rz*100)}",
            [(rr - 0.02, rz - 0.025), (rr + 0.012, rz - 0.02), (rr + 0.016, rz), (rr + 0.012, rz + 0.02), (rr - 0.02, rz + 0.025)],
            brass,
            steps=20,
        )

    # Scrolled ladder-rest crossbar arms (Z = 2.45 m)
    for sx in (-1, 1):
        add_tube_curve(
            f"LadderBar_{sx}",
            [(sx * 0.06, 0.0, 2.46), (sx * 0.22, 0.0, 2.48), (sx * 0.34, 0.0, 2.55), (sx * 0.36, 0.0, 2.46)],
            iron,
            bevel_depth=0.016,
            resolution=5,
            bevel_res=2,
        )
        add_tube_curve(
            f"LadderScroll_{sx}",
            [(sx * 0.07, 0.0, 2.24), (sx * 0.18, 0.0, 2.34), (sx * 0.26, 0.0, 2.46)],
            brass,
            bevel_depth=0.012,
            resolution=5,
            bevel_res=2,
        )

    # 2. Hexagonal Lantern Cage + Glowing Mantles + Domed Brass Crown (Z: 2.78 .. 3.62 m)
    # Warm glowing filament lantern mantle seated on base deck
    add_lathe_profile(
        "GlowingMantle",
        [(0.0, 2.80), (0.05, 2.82), (0.085, 2.94), (0.095, 3.08), (0.075, 3.22), (0.03, 3.28), (0.0, 3.28)],
        glow,
        steps=18,
    )
    # Translucent outer faceted glass housing
    add_lathe_profile(
        "LanternGlassPane",
        [(0.17, 2.81), (0.21, 3.04), (0.24, 3.28), (0.18, 3.30)],
        glass,
        steps=6,
    )
    # 6 curved bronze lantern corner struts
    strut = add_tube_curve(
        "LanternStrut",
        [(0.175, 0.0, 2.79), (0.215, 0.0, 3.04), (0.245, 0.0, 3.30)],
        brass,
        bevel_depth=0.014,
        resolution=4,
        bevel_res=2,
    )
    add_radial_array(strut, 6)

    # Domed cast-iron & brass crown cap with turned acorn finial
    add_lathe_profile(
        "LanternCrown",
        [
            (0.0, 3.27),
            (0.27, 3.28),
            (0.26, 3.33),
            (0.19, 3.40),
            (0.11, 3.46),
            (0.06, 3.50),
            (0.075, 3.54),
            (0.04, 3.59),
            (0.008, 3.64),
        ],
        iron,
        steps=20,
    )
    add_lathe_profile(
        "CrownRimBrass",
        [(0.24, 3.26), (0.28, 3.28), (0.28, 3.31), (0.24, 3.32)],
        brass,
        steps=20,
    )

    export_bundle(
        slot_id="k001",
        title="Cast-Iron Street Lamp",
        note="Fluted lathe-turned cast-iron boulevard lamp with scrolled ladder rests, hexagonal brass-and-glass lantern, and warm glowing filament core.",
        licence="CC-BY-4.0",
    )


if __name__ == "__main__":
    build()
