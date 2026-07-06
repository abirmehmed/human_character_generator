# Installation Guide

## System Requirements

- **OS**: Windows 10/11, macOS 10.15+, Linux (Ubuntu 20.04+)
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Disk**: 100MB for installation
- **GPU**: Optional (for Blender rendering)

## Step 1: Install Python

Download and install Python from [python.org](https://python.org)

During installation, check **"Add Python to PATH"**

Verify installation:
```bash
python --version
# Should show Python 3.8+
```

## Step 2: Install Dependencies

```bash
# Navigate to project directory
cd human_character_generator

# Install requirements
pip install -r requirements.txt
```

This installs:
- **PyQt6**: GUI framework
- **NumPy**: Math and array operations

Optional dependencies:
```bash
# For advanced mesh operations
pip install trimesh

# For image processing
pip install Pillow
```

## Step 3: Verify Installation

```bash
# Run tests
python test_generator.py

# Launch GUI
python main_gui.py

# Test CLI
python cli.py --list-presets
```

## Step 4: Install as Package (Optional)

```bash
# Install in development mode
pip install -e .

# Now you can use:
hchar-gen --preset momiji --output ./momiji.obj
hchar-gui
```

## Blender Setup

### Install Blender Add-on

1. Open Blender
2. Go to **Edit > Preferences > Add-ons**
3. Click **Install...**
4. Select `blender_addon.py`
5. Enable the add-on
6. Find it in **View3D > Sidebar > Character Gen**

### Alternative: Run Scripts Directly

1. Generate a Blender script:
   ```bash
   python cli.py --preset momiji --export-blend --output ./momiji.py
   ```

2. In Blender, go to **Scripting** workspace
3. Open the `.py` file
4. Click **Run Script**

## Troubleshooting

### PyQt6 Installation Issues

**Windows:**
```bash
pip install PyQt6 --only-binary :all:
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install python3-pyqt6
```

**macOS:**
```bash
pip install PyQt6
# If issues, try:
brew install pyqt@6
```

### Import Errors

Make sure you are in the project directory:
```bash
cd human_character_generator
python main_gui.py
```

Or add to PYTHONPATH:
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Blender Script Errors

- Ensure Blender version is 3.0+
- Check that the script uses correct indentation
- Verify file paths are absolute or relative to Blender file
