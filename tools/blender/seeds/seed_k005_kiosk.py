"""Seed k005: Octagonal Corner Newsstand Kiosk (showcase, 3.85 m tall).

Classic boulevard octagonal newsstand kiosk featuring a bevelled panelled timber base,
curved brass counter ledge, arched glazed display bays, scalloped patinated copper dome
roof with radial standing-seam ribs, glowing interior lamp, and hanging sign bracket.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from export_part import clear_scene, export_bundle, make_pbr_material
from arch_helpers import (
    add_arch_opening_frame,
    add_beveled_box,
    add_chamfered_prism,
    add_cylinder,
    add_lathe_profile,
    add_radial_array,
    add_tube_curve,
)


def build():
    clear_scene()

    granite = make_pbr_material("KioskGranitePlinth", (0.58, 0.55, 0.50), metallic=0.0, roughness=0.82)
    green_wood = make_pbr_material("KioskHeritageGreen", (0.14, 0.28, 0.22), metallic=0.08, roughness=0.52)
    brass = make_pbr_material("KioskPolishedBrass", (0.74, 0.57, 0.26), metallic=0.90, roughness=0.26)
    copper = make_pbr_material("KioskVerdigrisCopper", (0.27, 0.49, 0.43), metallic=0.70, roughness=0.40)
    glass = make_pbr_material("KioskDisplayGlass", (0.30, 0.44, 0.48), metallic=0.14, roughness=0.08, alpha=0.62)
    interior_glow = make_pbr_material(
        "KioskWarmInterior",
        (0.98, 0.87, 0.62),
        metallic=0.0,
        roughness=0.25,
        emission_color=(1.0, 0.84, 0.48),
        emission_strength=2.2,
    )

    # 1. Stepped octagonal granite sidewalk base (Z = 0.0 .. 0.14 m)
    add_lathe_profile(
        "KioskGraniteBase",
        [(0.0, 0.0), (1.36, 0.0), (1.36, 0.08), (1.28, 0.14), (0.0, 0.14)],
        granite,
        steps=16,
    )

    # 2. Panelled octagonal lower counter body (Z: 0.12 .. 1.05 m)
    add_chamfered_prism(
        "KioskLowerBody",
        (0.0, 0.0, 0.58),
        1.16,
        1.16,
        0.94,
        sides=8,
        mat=green_wood,
        bevel_width=0.035,
        segments=2,
        rot_z=math.pi / 8,
    )
    # 8 recessed brass moulding panel frames around lower octagon
    for i in range(8):
        ang = i * math.pi * 0.25
        ca, sa = math.cos(ang), math.sin(ang)
        r = 1.07
        panel = add_beveled_box(
            f"LowerPanel_{i}",
            (r * sa, -r * ca, 0.58),
            (0.68, 0.055, 0.64),
            brass,
            bevel_width=0.014,
            segments=2,
        )
        panel.rotation_euler = (0.0, 0.0, ang)

    # Moulded brass counter sill ledge wrapping all 8 sides (Z = 1.06 m)
    add_lathe_profile(
        "CounterLedge",
        [(0.0, 1.01), (1.14, 1.01), (1.30, 1.05), (1.32, 1.09), (1.26, 1.12), (0.98, 1.12), (0.0, 1.12)],
        brass,
        steps=16,
    )

    # 3. Upper Glazed Octagonal Display Chamber (Z: 1.08 .. 2.38 m)
    add_chamfered_prism(
        "KioskGlazingCore",
        (0.0, 0.0, 1.72),
        1.04,
        1.04,
        1.28,
        sides=8,
        mat=glass,
        bevel_width=0.015,
        segments=1,
        rot_z=math.pi / 8,
    )
    # Warm glowing central display pillar visible inside kiosk windows
    add_lathe_profile(
        "KioskInnerLampCore",
        [(0.0, 1.10), (0.58, 1.10), (0.62, 1.72), (0.54, 2.34), (0.0, 2.36)],
        interior_glow,
        steps=20,
    )

    # 8 turned corner columns placed explicitly (avoids Screw+Array origin overlap duplicates)
    for i in range(8):
        ang = i * math.pi * 0.25 + math.pi / 8.0
        add_lathe_profile(
            f"KioskCornerCol_{i}",
            [(0.0, 1.06), (0.080, 1.06), (0.065, 1.16), (0.056, 2.26), (0.082, 2.36), (0.0, 2.38)],
            green_wood,
            steps=20,
            location=(1.12 * math.cos(ang), 1.12 * math.sin(ang), 0.0),
        )
        # Decorative brass column capital collar ring
        add_lathe_profile(
            f"ColBrassRing_{i}",
            [(0.05, 2.20), (0.085, 2.24), (0.085, 2.29), (0.05, 2.32)],
            brass,
            steps=16,
            location=(1.12 * math.cos(ang), 1.12 * math.sin(ang), 0.0),
        )

    for i in range(8):
        ang = i * math.pi * 0.25
        ca, sa = math.cos(ang), math.sin(ang)
        r = 1.05
        arch = add_arch_opening_frame(
            f"KioskWindowArch_{i}",
            (r * sa, -r * ca, 1.10),
            span=0.66,
            arch_height=1.18,
            depth=0.10,
            thick=0.065,
            mat=green_wood,
            segments=14,
        )
        arch.rotation_euler = (0.0, 0.0, ang)

    # 4. Overhanging Scalloped Fascia Cornice & Verdigris Copper Ogee Dome (Z: 2.32 .. 3.88 m)
    add_lathe_profile(
        "KioskCornice",
        [(0.0, 2.30), (1.16, 2.30), (1.42, 2.38), (1.48, 2.48), (1.44, 2.58), (1.24, 2.62), (0.0, 2.62)],
        green_wood,
        steps=32,
    )
    # 16 brass ornamental dentil drops placed explicitly around cornice eaves
    for i in range(16):
        ang = i * (2.0 * math.pi / 16.0)
        add_lathe_profile(
            f"CorniceFinial_{i}",
            [(0.015, 2.23), (0.048, 2.28), (0.050, 2.34), (0.025, 2.39)],
            brass,
            steps=12,
            location=(1.36 * math.cos(ang), 1.36 * math.sin(ang), 0.0),
        )

    # Ogee-curved patinated copper cupola dome
    dome_profile = [
        (0.0, 2.58),
        (1.30, 2.58),
        (1.24, 2.72),
        (1.06, 2.92),
        (0.82, 3.12),
        (0.56, 3.28),
        (0.32, 3.42),
        (0.20, 3.52),
        (0.25, 3.58),
        (0.18, 3.66),
        (0.07, 3.78),
        (0.012, 3.88),
    ]
    add_lathe_profile("CopperOgeeDome", dome_profile, copper, steps=40)

    # 16 curved standing-seam brass dome ribs hugging the copper cupola
    dome_rib = add_tube_curve(
        "DomeBrassRib",
        [
            (1.30, 0.0, 2.58),
            (1.08, 0.0, 2.92),
            (0.84, 0.0, 3.12),
            (0.57, 0.0, 3.28),
            (0.24, 0.0, 3.52),
        ],
        brass,
        bevel_depth=0.024,
        resolution=12,
        bevel_res=4,
    )
    add_radial_array(dome_rib, 16)

    # 5. Scrolled wrought-brass hanging sign bracket projecting on the front-right corner
    add_tube_curve(
        "SignBracketTop",
        [(1.08, 0.0, 2.26), (1.34, 0.0, 2.28), (1.50, 0.0, 2.22)],
        brass,
        bevel_depth=0.016,
        resolution=6,
        bevel_res=2,
    )
    add_tube_curve(
        "SignBracketScroll",
        [(1.08, 0.0, 1.96), (1.22, 0.0, 2.12), (1.36, 0.0, 2.26)],
        brass,
        bevel_depth=0.012,
        resolution=6,
        bevel_res=2,
    )
    add_beveled_box("HangingSignPlaque", (1.32, 0.0, 2.04), (0.34, 0.036, 0.24), green_wood, bevel_width=0.010, segments=2)
    add_cylinder("SignHangerL", (1.22, 0.0, 2.20), 0.008, 0.008, 0.16, 8, brass)
    add_cylinder("SignHangerR", (1.42, 0.0, 2.20), 0.008, 0.008, 0.16, 8, brass)

    export_bundle(
        slot_id="k005",
        title="Octagonal Corner Newsstand Kiosk",
        note="Octagonal boulevard newsstand kiosk with panelled timber base, brass counter ledge, arched display windows, ribbed verdigris copper dome, and hanging sign.",
        licence="CC-BY-4.0",
    )


if __name__ == "__main__":
    build()
