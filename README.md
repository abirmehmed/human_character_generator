# 🧍 Human Character Generator

A Python application for generating realistic 3D human characters with parametric controls, exportable to Blender. Inspired by professional tools like MakeHuman, MetaHuman, and Character Creator.

![Preview](docs/preview.png)

## ✨ Features

- **Parametric Body Generation** — Adjust height, proportions, body type, age, and gender
- **Face Morphing System** — Control facial features with sliders
- **Realistic Presets** — Pre-configured characters like Momiji (DOA) and Tifa (FF7)
- **Multiple Export Formats** — OBJ, Blender Python scripts, FBX export scripts
- **PyQt6 GUI** — Intuitive interface with **real-time 3D preview** (matplotlib)
- **Command Line Interface** — Batch generation and automation support
- **Blender Integration** — Direct script generation with materials, armature, and vertex groups

## 🚀 Quick Start

### Installation

```bash
# Clone or download the project
cd human_character_generator

# Install dependencies
pip install -r requirements.txt

# Run the GUI
python main_gui.py

# Or use CLI
python cli.py --preset momiji --output ./momiji.obj --export-blend
```

### GUI Usage

1. **Select a Preset** — Choose "Momiji", "Tifa", or create a custom character
2. **Adjust Parameters** — Use sliders to modify body measurements and face features
3. **Generate** — Click "GENERATE CHARACTER" to create the mesh
4. **Export** — Choose OBJ, Blender Script, or FBX Script

### CLI Usage

```bash
# Generate Momiji preset
python cli.py --preset momiji --output ./momiji.obj --export-blend

# Custom character
python cli.py --custom --gender female --age young --body-type mesomorph \
              --height 1.70 --weight 60 --output ./my_char.obj --export-blend

# List all presets
python cli.py --list-presets

# Show character info without exporting
python cli.py --preset tifa --info
```

## 📁 Project Structure

```
human_character_generator/
├── config.py           # Data models, enums, presets
├── mesh_generator.py   # Procedural mesh engine
├── main_gui.py        # PyQt6 GUI application
├── cli.py             # Command-line interface
├── requirements.txt   # Python dependencies
├── README.md          # This file
├── assets/            # Texture templates, reference images
├── templates/         # Character template files
└── exports/           # Default export directory
```

## 🎨 Character Presets

| Preset | Description | Style |
|--------|-------------|-------|
| **Momiji** | Athletic female, DOA-inspired | Realistic |
| **Tifa** | Strong female, FF7-inspired | Realistic |
| **Generic Female** | Standard female proportions | Realistic |
| **Generic Male** | Standard male proportions | Realistic |

## 🔧 Blender Workflow

1. **Export Blender Script** from the GUI or CLI
2. **Open Blender** → Scripting tab
3. **Open the .py file** → Click "Run Script"
4. **The character appears** with:
   - Subdivision Surface modifier
   - Vertex groups for rigging
   - Basic armature (skeleton)
   - Skin material with subsurface scattering

### Post-Processing in Blender (for Momiji/Tifa quality)

```
1. Sculpt Mode → Add facial details
2. Add Hair → Particle system or Geometry Nodes hair curves
3. Clothing → Marvelous Designer or cloth simulation
4. Textures → Substance Painter or Blender texture paint
5. Rigging → Auto-Rig Pro or Rigify add-on
6. Shape Keys → Facial expressions
```

## 📊 Mesh Statistics

| Component | Vertices | Faces |
|-----------|----------|-------|
| Head | ~200 | ~350 |
| Torso | ~140 | ~240 |
| Arms (x2) | ~96 | ~160 |
| Legs (x2) | ~120 | ~200 |
| Hands (x2) | ~80 | ~120 |
| Feet (x2) | ~40 | ~60 |
| **Total** | **~676** | **~1,130** |

*With Subdivision Surface Level 2: ~10,000+ vertices*

## 🛠️ Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   GUI (PyQt6)   │────▶│  Config System  │────▶│  Mesh Builder   │
│   main_gui.py   │     │   config.py     │     │ mesh_generator  │
└─────────────────┘     └─────────────────┘     └────────┬────────┘
                                                         │
                              ┌──────────────────────────┼──────────┐
                              │                          │          │
                              ▼                          ▼          ▼
                        ┌─────────┐               ┌──────────┐ ┌────────┐
                        │   OBJ   │               │ Blender  │ │  FBX   │
                        │ Export  │               │ Script   │ │ Script │
                        └─────────┘               └──────────┘ └────────┘
```

## 🔌 API Usage

```python
from config import CharacterPreset, Gender, AgeGroup, BodyType, Ethnicity
from mesh_generator import HumanMeshBuilder, MeshExporter

# Create a custom character
preset = CharacterPreset(
    name="My Character",
    gender=Gender.FEMALE,
    age=AgeGroup.YOUNG_ADULT,
    body_type=BodyType.HOURGLASS,
    ethnicity=Ethnicity.ASIAN
)

# Build mesh
builder = HumanMeshBuilder(preset)
mesh = builder.build()

# Export
MeshExporter.export_obj(mesh, "./my_character.obj")
MeshExporter.export_blend_script(mesh, preset, "./my_character_blender.py")
```

## 📝 Roadmap

- [ ] **Hair System** — Procedural hair generation with curves
- [ ] **Clothing System** — Parametric clothing templates
- [ ] **Face Sculpting** — Detailed facial topology
- [ ] **Texture Generation** — Procedural skin textures
- [ ] **Pose System** — Predefined poses (A-pose, T-pose, etc.)
- [ ] **Animation Ready** — Full rig with IK/FK
- [ ] **Blender Add-on** — Native Blender integration
- [ ] **3D Preview** — OpenGL-based real-time preview
- [ ] **Import/Export** — Support for glTF, USD formats

## 🤝 Contributing

Contributions welcome! Areas needing help:
- Better mesh topology for sculpting
- Hair generation algorithms
- Clothing simulation
- Blender add-on development
- Documentation and tutorials

## 📄 License

MIT License — Free for personal and commercial use.

## 🙏 Acknowledgments

- Inspired by MakeHuman, MetaHuman, and Character Creator
- Built with Python, NumPy, and PyQt6
- For Blender integration
