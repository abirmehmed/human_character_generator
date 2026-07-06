"""
Human Character Generator - CLI
Command-line interface for batch generation and automation.
"""

import argparse
import sys
import os
from pathlib import Path

from config import (
    Gender, AgeGroup, BodyType, Ethnicity,
    CharacterPreset, PRESETS
)
from mesh_generator import RealisticHumanBuilder, MeshExporter


def create_parser():
    parser = argparse.ArgumentParser(
        description="Human Character Generator - Create realistic 3D human characters",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --preset momiji --output ./my_character.obj
  %(prog)s --gender female --age young --body-type mesomorph --height 1.70
  %(prog)s --preset tifa --export-blend --output ./tifa_script.py
  %(prog)s --custom --height 1.75 --weight 65 --gender female
        """
    )

    # Preset selection
    preset_group = parser.add_mutually_exclusive_group()
    preset_group.add_argument(
        "--preset", "-p",
        choices=["momiji", "tifa", "generic_female", "generic_male"],
        help="Use a predefined character preset"
    )
    preset_group.add_argument(
        "--custom", "-c",
        action="store_true",
        help="Create a custom character with manual parameters"
    )

    # Basic parameters
    parser.add_argument(
        "--gender", "-g",
        choices=["female", "male", "androgynous"],
        default="female",
        help="Character gender (default: female)"
    )
    parser.add_argument(
        "--age", "-a",
        choices=["child", "teen", "young", "adult", "middle", "elderly"],
        default="young",
        help="Age group (default: young)"
    )
    parser.add_argument(
        "--body-type", "-b",
        choices=["ectomorph", "mesomorph", "endomorph", "hourglass", 
                 "pear", "inverted_triangle"],
        default="mesomorph",
        help="Body type (default: mesomorph)"
    )
    parser.add_argument(
        "--ethnicity", "-e",
        choices=["caucasian", "asian", "african", "latino", "mixed"],
        default="asian",
        help="Ethnicity (default: asian)"
    )

    # Measurements
    parser.add_argument(
        "--height", "-H",
        type=float, default=1.65,
        help="Height in meters (default: 1.65)"
    )
    parser.add_argument(
        "--weight", "-W",
        type=float, default=58.0,
        help="Weight in kg (default: 58)"
    )
    parser.add_argument(
        "--shoulder-width",
        type=float, default=0.38,
        help="Shoulder width in meters (default: 0.38)"
    )
    parser.add_argument(
        "--waist-width",
        type=float, default=0.26,
        help="Waist width in meters (default: 0.26)"
    )
    parser.add_argument(
        "--hip-width",
        type=float, default=0.36,
        help="Hip width in meters (default: 0.36)"
    )

    # Style
    parser.add_argument(
        "--style",
        choices=["realistic", "stylized", "anime"],
        default="realistic",
        help="Art style (default: realistic)"
    )
    parser.add_argument(
        "--muscle",
        type=float, default=0.5,
        help="Muscle definition 0-1 (default: 0.5)"
    )

    # Export options
    parser.add_argument(
        "--output", "-o",
        default="./character.obj",
        help="Output file path (default: ./character.obj)"
    )
    parser.add_argument(
        "--export-blend", "-B",
        action="store_true",
        help="Also export a Blender Python script"
    )
    parser.add_argument(
        "--export-fbx", "-F",
        action="store_true",
        help="Also export an FBX export script"
    )
    parser.add_argument(
        "--info", "-i",
        action="store_true",
        help="Show character info without exporting"
    )
    parser.add_argument(
        "--list-presets", "-l",
        action="store_true",
        help="List available presets"
    )

    return parser


def build_preset_from_args(args) -> CharacterPreset:
    """Build a CharacterPreset from CLI arguments"""
    if args.preset:
        preset = PRESETS.get(args.preset, CharacterPreset())
        print(f"Using preset: {preset.name}")
        return preset

    # Custom preset from args
    preset = CharacterPreset()
    preset.name = "Custom Character"
    preset.gender = Gender(args.gender)
    preset.age = AgeGroup(args.age)
    preset.body_type = BodyType(args.body_type)
    preset.ethnicity = Ethnicity(args.ethnicity)
    preset.style = args.style
    preset.muscle_definition = args.muscle

    # Override measurements
    m = preset.measurements
    m.height = args.height
    m.weight = args.weight
    m.shoulder_width = args.shoulder_width
    m.waist_width = args.waist_width
    m.hip_width = args.hip_width

    return preset


def print_character_info(preset: CharacterPreset, mesh=None):
    """Print character information"""
    print("\n" + "=" * 60)
    print(f"  CHARACTER: {preset.name}")
    print("=" * 60)
    print(f"  Gender:      {preset.gender.value}")
    print(f"  Age:         {preset.age.value}")
    print(f"  Body Type:   {preset.body_type.value}")
    print(f"  Ethnicity:   {preset.ethnicity.value}")
    print(f"  Style:       {preset.style}")
    print(f"  Muscle Def:  {preset.muscle_definition}")
    print("\n  Measurements:")
    m = preset.measurements
    print(f"    Height:        {m.height:.2f} m")
    print(f"    Weight:        {m.weight:.1f} kg")
    print(f"    Shoulder Width: {m.shoulder_width:.3f} m")
    print(f"    Chest Width:    {m.chest_width:.3f} m")
    print(f"    Waist Width:    {m.waist_width:.3f} m")
    print(f"    Hip Width:      {m.hip_width:.3f} m")
    print(f"    Arm Length:     {m.arm_length:.3f} m")
    print(f"    Leg Length:     {m.leg_length:.3f} m")

    if mesh:
        stats = mesh.get_stats()
        print(f"\n  Mesh Statistics:")
        print(f"    Vertices: {stats['vertices']}")
        print(f"    Faces:    {stats['faces']}")
        print(f"    Groups:   {', '.join(stats['groups'])}")
    print("=" * 60 + "\n")


def main():
    parser = create_parser()
    args = parser.parse_args()

    # List presets
    if args.list_presets:
        print("\nAvailable Presets:")
        for key, preset in PRESETS.items():
            print(f"  {key:20s} - {preset.name}")
            print(f"    Gender: {preset.gender.value}, Age: {preset.age.value}, "
                  f"Body: {preset.body_type.value}")
        print()
        return 0

    # Build preset
    preset = build_preset_from_args(args)

    # Info only mode
    if args.info:
        print_character_info(preset)
        return 0

    # Generate mesh
    print(f"Generating character mesh...")
    builder = RealisticHumanBuilder(preset)
    mesh = builder.build()

    print_character_info(preset, mesh)

    # Export OBJ
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    MeshExporter.export_obj(mesh, str(output_path))
    print(f"[OK] OBJ exported to: {output_path}")

    # Export Blender script
    if args.export_blend:
        blend_path = output_path.with_suffix('.py')
        MeshExporter.export_blend_script(mesh, preset, str(blend_path))
        print(f"[OK] Blender script exported to: {blend_path}")

    # Export FBX script
    if args.export_fbx:
        fbx_path = output_path.with_suffix('.fbx')
        MeshExporter.export_fbx_script(mesh, str(fbx_path))
        print(f"[OK] FBX export script created")

    print("\nDone! Open the files in Blender to refine your character.")
    print("For Momiji/Tifa quality, add:")
    print("  - Subdivision Surface modifier (Level 2-3)")
    print("  - Sculpt mode for facial details")
    print("  - Hair particle system or hair curves")
    print("  - Skin material with subsurface scattering")

    return 0


if __name__ == "__main__":
    sys.exit(main())
