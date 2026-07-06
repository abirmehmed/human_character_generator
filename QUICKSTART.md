# 🚀 QUICK START GUIDE
# Human Character Generator

# ============================================================
# STEP 1: INSTALL DEPENDENCIES
# ============================================================

# Open your terminal/command prompt and run:

pip install PyQt6 numpy

# Or if you have the requirements.txt:
pip install -r requirements.txt

# ============================================================
# STEP 2: NAVIGATE TO PROJECT FOLDER
# ============================================================

# Windows:
cd C:\Users\YourName\human_character_generator

# macOS/Linux:
cd ~/human_character_generator

# ============================================================
# STEP 3: RUN THE APPLICATION
# ============================================================

# OPTION A: GUI MODE (Recommended for beginners)
# -----------------------------------------------
python main_gui.py

# This opens a window with:
#   - Preset selector (Momiji, Tifa, etc.)
#   - Sliders for body measurements
#   - Face feature controls
#   - Export buttons (OBJ, Blender Script, FBX)
#   - Real-time preview


# OPTION B: COMMAND LINE (For automation/batch)
# -----------------------------------------------

# List available presets
python cli.py --list-presets

# Generate Momiji preset as OBJ
python cli.py --preset momiji --output ./momiji.obj --export-blend

# Generate Tifa preset as OBJ + Blender script
python cli.py --preset tifa --output ./tifa.obj --export-blend

# Create custom character
python cli.py --custom \
    --gender female \
    --age young \
    --body-type mesomorph \
    --height 1.70 \
    --weight 60 \
    --ethnicity asian \
    --output ./my_character.obj \
    --export-blend


# OPTION C: PYTHON SCRIPT (For programmers)
# -----------------------------------------

# Create a new Python file, e.g., "generate_my_char.py":

from config import CharacterPreset, Gender, AgeGroup, BodyType, Ethnicity
from mesh_generator import HumanMeshBuilder, MeshExporter

# 1. Create a preset
preset = CharacterPreset(
    name="My Character",
    gender=Gender.FEMALE,
    age=AgeGroup.YOUNG_ADULT,
    body_type=BodyType.HOURGLASS,
    ethnicity=Ethnicity.ASIAN,
    style="realistic",
    muscle_definition=0.7
)

# 2. Customize measurements
preset.measurements.height = 1.68
preset.measurements.weight = 55
preset.measurements.shoulder_width = 0.37
preset.measurements.waist_width = 0.24
preset.measurements.hip_width = 0.35

# 3. Build the mesh
builder = HumanMeshBuilder(preset)
mesh = builder.build()

# 4. Check stats
print(f"Generated: {mesh.get_stats()}")

# 5. Export
MeshExporter.export_obj(mesh, "./my_character.obj")
MeshExporter.export_blend_script(mesh, preset, "./my_character_blender.py")

print("Done! Check ./my_character.obj and ./my_character_blender.py")


# ============================================================
# STEP 4: OPEN IN BLENDER
# ============================================================

# METHOD 1: Run the Blender Python Script
# ----------------------------------------
# 1. Open Blender
# 2. Go to "Scripting" tab (top of window)
# 3. Click "Open" button
# 4. Select the generated .py file (e.g., momiji_blender.py)
# 5. Click "Run Script" button (play icon)
# 6. The character appears in the 3D viewport!


# METHOD 2: Import OBJ File
# --------------------------
# 1. Open Blender
# 2. File > Import > Wavefront (.obj)
# 3. Select the .obj file
# 4. In import settings:
#      Forward: -Z Forward
#      Up: Y Up
# 5. Click "Import OBJ"


# ============================================================
# STEP 5: REFINE IN BLENDER (For Momiji/Tifa Quality)
# ============================================================

# 1. ADD SUBDIVISION
#    - Select mesh
#    - Add Modifier > Subdivision Surface
#    - Levels: 2 (Viewport), 3 (Render)

# 2. SCULPT FACE DETAILS
#    - Enter Sculpt Mode
#    - Use Draw/Inflate/Pinch brushes
#    - Add: eyes, nose, lips, cheekbones

# 3. ADD HAIR
#    - Particle System > Hair
#    - Or Geometry Nodes > Hair Curves (Blender 4.x)

# 4. ADD CLOTHING
#    - Duplicate body mesh
#    - Shrinkwrap to body
#    - Solidify modifier for thickness

# 5. ADD MATERIALS
#    - Principled BSDF
#    - Subsurface Scattering for skin
#    - Normal maps for pores

# 6. RIGGING
#    - Install Auto-Rig Pro or Rigify
#    - Match armature to character
#    - Weight paint if needed

# ============================================================
# TROUBLESHOOTING
# ============================================================

# Problem: "ModuleNotFoundError: No module named 'PyQt6'"
# Solution: pip install PyQt6

# Problem: "No module named 'config'"
# Solution: Make sure you're in the project folder
#           cd human_character_generator
#           python main_gui.py

# Problem: GUI window doesn't appear
# Solution: Try running from terminal, not IDE

# Problem: Blender script error
# Solution: Use Blender 3.0 or higher
#           Check indentation in the .py file

# ============================================================
