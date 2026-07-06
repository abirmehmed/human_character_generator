"""
Test script for Human Character Generator
Generates sample characters and exports them.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import CharacterPreset, Gender, AgeGroup, BodyType, Ethnicity, PRESETS
from mesh_generator import RealisticHumanBuilder, MeshExporter


def test_preset(preset_key: str):
    """Test generating a character from a preset"""
    print(f"\n{'='*60}")
    print(f"Testing preset: {preset_key}")
    print(f"{'='*60}")

    preset = PRESETS.get(preset_key)
    if not preset:
        print(f"Preset '{preset_key}' not found!")
        return

    print(f"Name: {preset.name}")
    print(f"Gender: {preset.gender.value}")
    print(f"Age: {preset.age.value}")
    print(f"Body Type: {preset.body_type.value}")
    print(f"Ethnicity: {preset.ethnicity.value}")

    # Build measurements
    m = preset.build_measurements()
    print(f"\nMeasurements:")
    print(f"  Height: {m.height:.2f}m")
    print(f"  Weight: {m.weight:.1f}kg")
    print(f"  Shoulder: {m.shoulder_width:.3f}m")
    print(f"  Chest: {m.chest_width:.3f}m")
    print(f"  Waist: {m.waist_width:.3f}m")
    print(f"  Hip: {m.hip_width:.3f}m")
    print(f"  Arm: {m.arm_length:.3f}m")
    print(f"  Leg: {m.leg_length:.3f}m")

    # Generate mesh
    print(f"\nGenerating mesh...")
    builder = RealisticHumanBuilder(preset)
    mesh = builder.build()

    stats = mesh.get_stats()
    print(f"\nMesh Statistics:")
    print(f"  Vertices: {stats['vertices']}")
    print(f"  Faces: {stats['faces']}")
    print(f"  Groups: {', '.join(stats['groups'])}")
    print(f"  Bounds: {stats['bounds']}")

    # Export
    export_dir = "./test_exports"
    os.makedirs(export_dir, exist_ok=True)

    obj_path = os.path.join(export_dir, f"{preset_key}.obj")
    MeshExporter.export_obj(mesh, obj_path)

    blend_path = os.path.join(export_dir, f"{preset_key}_blender.py")
    MeshExporter.export_blend_script(mesh, preset, blend_path)

    print(f"\nExported:")
    print(f"  OBJ: {obj_path}")
    print(f"  Blender Script: {blend_path}")
    print(f"  [OK] Success!")

    return mesh


def test_all_presets():
    """Test all presets"""
    print("\n" + "="*60)
    print("HUMAN CHARACTER GENERATOR - TEST SUITE")
    print("="*60)

    for preset_key in PRESETS.keys():
        try:
            test_preset(preset_key)
        except Exception as e:
            print(f"[ERROR] {preset_key}: {str(e)}")
            import traceback
            traceback.print_exc()

    print("\n" + "="*60)
    print("All tests completed!")
    print("="*60)


def test_custom_character():
    """Test creating a custom character"""
    print("\n" + "="*60)
    print("Testing Custom Character")
    print("="*60)

    preset = CharacterPreset(
        name="Custom Hero",
        gender=Gender.MALE,
        age=AgeGroup.ADULT,
        body_type=BodyType.MESOMORPH,
        ethnicity=Ethnicity.CAUCASIAN,
        style="realistic",
        muscle_definition=0.9
    )

    # Customize measurements
    m = preset.measurements
    m.height = 1.85
    m.weight = 85
    m.shoulder_width = 0.48
    m.chest_width = 0.42
    m.waist_width = 0.32
    m.hip_width = 0.38
    m.arm_length = 0.78
    m.leg_length = 0.92

    print(f"Custom: {preset.name}")
    print(f"Height: {m.height}m, Weight: {m.weight}kg")

    builder = RealisticHumanBuilder(preset)
    mesh = builder.build()

    stats = mesh.get_stats()
    print(f"Generated: {stats['vertices']} vertices, {stats['faces']} faces")

    export_dir = "./test_exports"
    os.makedirs(export_dir, exist_ok=True)
    MeshExporter.export_obj(mesh, os.path.join(export_dir, "custom_hero.obj"))

    print("[OK] Custom character exported!")


if __name__ == "__main__":
    test_all_presets()
    test_custom_character()
