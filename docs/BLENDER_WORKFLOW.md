# Blender Workflow Guide

## From Generator to Momiji/Tifa Quality

This guide shows you how to take the output from Human Character Generator and achieve professional-quality results in Blender.

---

## Step 1: Import the Character

### Method A: Run Blender Script
1. Open Blender
2. Go to **Scripting** workspace
3. Click **Open** and select the generated `.py` file
4. Click **Run Script**
5. The character appears with armature and materials

### Method B: Import OBJ
1. Go to **File > Import > Wavefront (.obj)**
2. Select the `.obj` file
3. In import settings:
   - Forward: -Z Forward
   - Up: Y Up
   - Split by Group (for vertex groups)

---

## Step 2: Subdivision Surface

1. Select the mesh
2. Add **Subdivision Surface** modifier
   - Levels Viewport: 2
   - Levels Render: 3
3. Add **Multiresolution** modifier (for sculpting)
   - Subdivide 3-4 times

---

## Step 3: Sculpt Mode (Facial Details)

1. Enter **Sculpt Mode**
2. Use these brushes:
   - **Draw**: General shaping
   - **Inflate**: Lips, cheeks
   - **Pinch**: Nose bridge, eye corners
   - **Smooth**: Blend transitions
   - **Grab**: Move features

### Momiji-specific details:
- Sharp jawline
- Defined cheekbones
- Slightly upturned eyes
- Small nose with defined bridge
- Full but not oversized lips

### Tifa-specific details:
- Strong jaw with soft chin
- Almond-shaped eyes
- Defined brow ridge
- Athletic neck muscles
- Slightly wider shoulders

---

## Step 4: Hair System

### Particle Hair (Blender 3.x)
1. Select mesh, enter **Particle Edit** mode
2. Add **Hair** particle system
3. Settings:
   - Hair Length: 0.3-0.8m
   - Number: 10,000-50,000
   - Clump: 0.3-0.5
   - Roughness: 0.1-0.3

### Geometry Nodes Hair (Blender 4.x)
1. Use **Hair Curves** system
2. Generate from surface
3. Style with curves tools

### Momiji Hair:
- Long straight hair (0.6m+)
- Side-swept bangs
- Ponytail or loose style

### Tifa Hair:
- Long black hair (0.5m+)
- Center part
- Slight wave

---

## Step 5: Skin Material (Advanced)

### Principled BSDF Setup:
```
Base Color: #E8C4B8 (warm skin tone)
Subsurface: 0.1-0.15
Subsurface Radius: 1.0, 0.4, 0.1
Subsurface Color: #FF9999
Roughness: 0.4-0.5
Specular: 0.3
Normal Map: Skin pores detail
```

### Add SSS for realism:
1. Add **Subsurface Scattering** node
2. Mix with base color
3. Use skin texture maps:
   - Diffuse/Albedo
   - Normal
   - Roughness
   - Subsurface

---

## Step 6: Clothing

### Option A: Marvelous Designer
1. Export character as OBJ
2. Import to Marvelous Designer
3. Create garments
4. Simulate and export back

### Option B: Blender Cloth
1. Duplicate body mesh
2. Shrinkwrap to body
3. Add thickness (Solidify modifier)
4. Sculpt folds and wrinkles

### Momiji Outfit:
- Traditional Japanese-inspired
- Form-fitting top
- Short skirt or shorts
- Arm guards
- Boots

### Tifa Outfit:
- White tank top
- Black mini-skirt
- Red suspenders
- Leather gloves
- Boots

---

## Step 7: Rigging (Auto-Rig Pro)

### Using Auto-Rig Pro Add-on:
1. Install Auto-Rig Pro
2. Select mesh
3. **ARP > Rig > Add Armature**
4. Match to character proportions
5. **Bind** mesh to armature
6. Add **corrective shape keys**

### Using Rigify:
1. Enable Rigify add-on
2. Add **Human (Meta-Rig)**
3. Scale to match character
4. Generate rig
5. Parent mesh with automatic weights

---

## Step 8: Shape Keys (Expressions)

### Essential shape keys:
- Brow up/down
- Eye blink
- Eye squint
- Smile (mouth corners up)
- Frown
- Jaw open
- Lip pucker
- Cheek puff

### Create in Blender:
1. Select mesh
2. Properties > Data > Shape Keys
3. Add **Basis** (default)
4. Add new shape keys
5. Edit mesh in Edit Mode for each key

---

## Step 9: Lighting & Rendering

### Studio Lighting Setup:
```
Key Light:    Area light, 45 front, warm
Fill Light:   Area light, -45 front, cool
Rim Light:    Behind character, bright
Background:   Gradient or HDRI
```

### Eevee Settings:
- Bloom: On (subtle)
- Screen Space Reflections: On
- Ambient Occlusion: On
- Subsurface Scattering: On

### Cycles Settings:
- Samples: 128-512
- Denoising: OptiX or OpenImageDenoise
- Caustics: Off (faster)

---

## Step 10: Export to Game Engines

### Unity:
1. Export as FBX
2. Settings:
   - Apply Transform
   - Armature
   - Animation
   - Scale: 0.01 (meters to cm)

### Unreal Engine:
1. Export as FBX
2. Import with:
   - Import Mesh
   - Import Animations
   - Import Materials
   - Normal Import Method: Import Normals and Tangents

---

## Recommended Add-ons

| Add-on | Purpose | Cost |
|--------|---------|------|
| Auto-Rig Pro | Professional rigging | $40 |
| Human Generator | Alternative character gen | $80 |
| Hair Tool | Procedural hair | $40 |
| FaceBuilder | Face from photos | Free/Paid |
| MeshMachine | Mesh operations | $40 |

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Mesh too blocky | Increase subdivision levels |
| Jagged edges | Enable Auto Smooth, 30 |
| Texture stretching | Check UV unwrap |
| Rig does not deform | Repaint weights in Weight Paint mode |
| Hair clips through | Use collision on body mesh |
| Slow viewport | Use Simplify settings, lower subdivision |

---

## Next Steps

1. **Animation**: Create walk cycle, idle pose
2. **Cloth simulation**: Add physics-based clothing
3. **Facial animation**: Use shape keys for lip sync
4. **Environment**: Create a scene/background
5. **Post-processing**: Compositing in Blender or external
