# API Reference

## Core Classes

### CharacterPreset

Main configuration class for character generation.

```python
from config import CharacterPreset, Gender, AgeGroup, BodyType, Ethnicity

preset = CharacterPreset(
    name="My Character",
    gender=Gender.FEMALE,
    age=AgeGroup.YOUNG_ADULT,
    body_type=BodyType.HOURGLASS,
    ethnicity=Ethnicity.ASIAN,
    style="realistic",
    muscle_definition=0.5,
    skin_tone=0.3
)
```

**Attributes:**
- `name` (str): Character name
- `gender` (Gender): FEMALE, MALE, ANDROGYNOUS
- `age` (AgeGroup): CHILD, TEEN, YOUNG, ADULT, MIDDLE, ELDERLY
- `body_type` (BodyType): ECTOMORPH, MESOMORPH, ENDOMORPH, HOURGLASS, PEAR, INVERTED_TRIANGLE
- `ethnicity` (Ethnicity): CAUCASIAN, ASIAN, AFRICAN, LATINO, MIXED
- `style` (str): "realistic", "stylized", "anime"
- `muscle_definition` (float): 0.0 to 1.0
- `skin_tone` (float): 0.0 (pale) to 1.0 (dark)
- `measurements` (BodyMeasurements): Anthropometric data
- `face` (FaceFeatures): Facial morph targets

**Methods:**
- `build_measurements()`: Apply gender/age/body_type modifiers and return BodyMeasurements

---

### BodyMeasurements

Anthropometric measurements in meters.

```python
from config import BodyMeasurements

m = BodyMeasurements()
m.height = 1.70
m.weight = 60.0
m.shoulder_width = 0.40
m.apply_gender(Gender.FEMALE)
m.apply_age(AgeGroup.YOUNG_ADULT)
m.apply_body_type(BodyType.MESOMORPH)
```

**Key Attributes:**
- `height` (float): Total height in meters
- `weight` (float): Weight in kg
- `head_height`, `head_width`, `head_depth`: Head dimensions
- `shoulder_width`, `chest_width`, `waist_width`, `hip_width`: Torso widths
- `arm_length`, `upper_arm_length`, `forearm_length`: Arm lengths
- `leg_length`, `thigh_length`, `calf_length`: Leg lengths
- `leg_to_torso_ratio`, `shoulder_to_hip_ratio`, `waist_to_hip_ratio`: Proportions

---

### HumanMeshBuilder

Main mesh generation engine.

```python
from mesh_generator import HumanMeshBuilder

builder = HumanMeshBuilder(preset)
mesh = builder.build()
```

**Methods:**
- `build() -> Mesh`: Generate complete character mesh
- `build_head()`, `build_neck()`, `build_torso()`, `build_arms()`, `build_legs()`: Build individual parts

---

### Mesh

Container for generated mesh data.

```python
from mesh_generator import Mesh

mesh = Mesh("Character")
idx = mesh.add_vertex(x, y, z, group="head")
mesh.add_face(idx1, idx2, idx3)
mesh.add_quad(a, b, c, d)
mesh.calculate_normals()
stats = mesh.get_stats()
```

**Attributes:**
- `vertices` (List[Vertex]): All vertices
- `faces` (List[Tuple]): Face indices
- `vertex_groups` (Dict[str, List[int]]): Named vertex groups

---

### MeshExporter

Export mesh to various formats.

```python
from mesh_generator import MeshExporter

# Export OBJ
MeshExporter.export_obj(mesh, "./character.obj")

# Export Blender script
MeshExporter.export_blend_script(mesh, preset, "./character.py")

# Export FBX script
MeshExporter.export_fbx_script(mesh, "./character.fbx")
```

---

## Enums

### Gender
```python
Gender.FEMALE
Gender.MALE
Gender.ANDROGYNOUS
```

### AgeGroup
```python
AgeGroup.CHILD      # 5-12 years
AgeGroup.TEEN       # 13-19 years
AgeGroup.YOUNG_ADULT # 20-29 years
AgeGroup.ADULT      # 30-49 years
AgeGroup.MIDDLE_AGED # 50-64 years
AgeGroup.ELDERLY    # 65+ years
```

### BodyType
```python
BodyType.ECTOMORPH          # Slim, lean
BodyType.MESOMORPH          # Athletic, muscular
BodyType.ENDOMORPH          # Round, soft
BodyType.HOURGLASS          # Feminine curvy
BodyType.PEAR               # Wider hips
BodyType.INVERTED_TRIANGLE  # Broad shoulders
```

### Ethnicity
```python
Ethnicity.CAUCASIAN
Ethnicity.ASIAN
Ethnicity.AFRICAN
Ethnicity.LATINO
Ethnicity.MIXED
```

---

## Presets

Built-in character presets.

```python
from config import PRESETS

momiji = PRESETS["momiji"]
tifa = PRESETS["tifa"]
female = PRESETS["generic_female"]
male = PRESETS["generic_male"]
```

---

## CLI Usage

```bash
# Generate with preset
python cli.py --preset momiji --output ./momiji.obj --export-blend

# Custom character
python cli.py --custom --gender female --age young --body-type mesomorph \\
              --height 1.70 --weight 60 --output ./my_char.obj

# List presets
python cli.py --list-presets

# Info only
python cli.py --preset tifa --info
```

---

## GUI Usage

```python
from main_gui import CharacterGeneratorApp
import sys
from PyQt6.QtWidgets import QApplication

app = QApplication(sys.argv)
window = CharacterGeneratorApp()
window.show()
sys.exit(app.exec())
```

Or simply:
```bash
python main_gui.py
```
