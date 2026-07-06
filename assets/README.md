# Assets Directory

This directory contains templates and reference materials for character generation.

## Contents

- `textures/` - Skin texture templates, normal maps
- `reference/` - Reference images for proportions
- `templates/` - Base mesh templates
- `presets/` - Custom preset JSON files

## Skin Texture Templates

Place your skin texture maps here:
- `skin_diffuse.png` - Base color/albedo
- `skin_normal.png` - Normal map for pores
- `skin_roughness.png` - Roughness variation
- `skin_subsurface.png` - Subsurface scattering mask

## Reference Images

Add reference images for character styles:
- `momiji_reference.jpg` - Momiji proportions
- `tifa_reference.jpg` - Tifa proportions
- `anatomy_reference.jpg` - General anatomy

## Custom Presets

Save your custom character configurations as JSON:
```json
{
  "name": "My Custom Character",
  "gender": "female",
  "age": "young",
  "body_type": "mesomorph",
  "ethnicity": "asian",
  "measurements": {
    "height": 1.65,
    "weight": 55,
    "shoulder_width": 0.36
  }
}
```
