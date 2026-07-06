bl_info = {
    "name": "Human Character Generator",
    "author": "AI Assistant",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Character Gen",
    "description": "Generate realistic human characters with parametric controls",
    "warning": "",
    "doc_url": "",
    "category": "Mesh",
}

import bpy
import bmesh
import math
import json
from bpy.props import (
    FloatProperty, EnumProperty, StringProperty, 
    IntProperty, BoolProperty
)
from bpy.types import (
    Panel, Operator, PropertyGroup, AddonPreferences
)


# =============================================================================
# PROPERTY GROUPS
# =============================================================================

class HCG_BodyProperties(PropertyGroup):
    height: FloatProperty(
        name="Height",
        description="Character height in meters",
        default=1.65,
        min=0.8, max=2.5,
        subtype='DISTANCE'
    )
    weight: FloatProperty(
        name="Weight",
        description="Character weight in kg",
        default=58.0,
        min=20.0, max=200.0,
        subtype='WEIGHT'
    )
    shoulder_width: FloatProperty(
        name="Shoulder Width",
        default=0.38,
        min=0.2, max=0.8,
        subtype='DISTANCE'
    )
    chest_width: FloatProperty(
        name="Chest Width",
        default=0.32,
        min=0.15, max=0.6,
        subtype='DISTANCE'
    )
    waist_width: FloatProperty(
        name="Waist Width",
        default=0.26,
        min=0.1, max=0.5,
        subtype='DISTANCE'
    )
    hip_width: FloatProperty(
        name="Hip Width",
        default=0.36,
        min=0.15, max=0.7,
        subtype='DISTANCE'
    )
    arm_length: FloatProperty(
        name="Arm Length",
        default=0.70,
        min=0.3, max=1.2,
        subtype='DISTANCE'
    )
    leg_length: FloatProperty(
        name="Leg Length",
        default=0.85,
        min=0.4, max=1.4,
        subtype='DISTANCE'
    )


class HCG_FaceProperties(PropertyGroup):
    face_width: FloatProperty(name="Face Width", default=1.0, min=0.5, max=1.5)
    face_length: FloatProperty(name="Face Length", default=1.0, min=0.5, max=1.5)
    eye_size: FloatProperty(name="Eye Size", default=1.0, min=0.5, max=1.5)
    eye_spacing: FloatProperty(name="Eye Spacing", default=1.0, min=0.5, max=1.5)
    nose_length: FloatProperty(name="Nose Length", default=1.0, min=0.5, max=1.5)
    nose_width: FloatProperty(name="Nose Width", default=1.0, min=0.5, max=1.5)
    mouth_width: FloatProperty(name="Mouth Width", default=1.0, min=0.5, max=1.5)
    lip_fullness: FloatProperty(name="Lip Fullness", default=1.0, min=0.5, max=1.5)
    jaw_width: FloatProperty(name="Jaw Width", default=1.0, min=0.5, max=1.5)
    cheekbone: FloatProperty(name="Cheekbone", default=1.0, min=0.5, max=1.5)


class HCG_CharacterProperties(PropertyGroup):
    name: StringProperty(
        name="Character Name",
        default="Character_01"
    )
    gender: EnumProperty(
        name="Gender",
        items=[
            ('FEMALE', "Female", ""),
            ('MALE', "Male", ""),
            ('ANDROGYNOUS', "Androgynous", ""),
        ],
        default='FEMALE'
    )
    age: EnumProperty(
        name="Age Group",
        items=[
            ('CHILD', "Child", ""),
            ('TEEN', "Teen", ""),
            ('YOUNG', "Young Adult", ""),
            ('ADULT', "Adult", ""),
            ('MIDDLE', "Middle Aged", ""),
            ('ELDERLY', "Elderly", ""),
        ],
        default='YOUNG'
    )
    body_type: EnumProperty(
        name="Body Type",
        items=[
            ('ECTOMORPH', "Ectomorph (Slim)", ""),
            ('MESOMORPH', "Mesomorph (Athletic)", ""),
            ('ENDOMORPH', "Endomorph (Soft)", ""),
            ('HOURGLASS', "Hourglass (Curvy)", ""),
            ('PEAR', "Pear (Wide Hips)", ""),
            ('INVERTED', "Inverted Triangle (Broad)", ""),
        ],
        default='MESOMORPH'
    )
    ethnicity: EnumProperty(
        name="Ethnicity",
        items=[
            ('CAUCASIAN', "Caucasian", ""),
            ('ASIAN', "Asian", ""),
            ('AFRICAN', "African", ""),
            ('LATINO', "Latino", ""),
            ('MIXED', "Mixed", ""),
        ],
        default='ASIAN'
    )
    style: EnumProperty(
        name="Style",
        items=[
            ('REALISTIC', "Realistic", ""),
            ('STYLIZED', "Stylized", ""),
            ('ANIME', "Anime", ""),
        ],
        default='REALISTIC'
    )
    muscle_definition: FloatProperty(
        name="Muscle Definition",
        default=0.5,
        min=0.0, max=1.0,
        subtype='FACTOR'
    )

    # Sub-property groups
    body: bpy.props.PointerProperty(type=HCG_BodyProperties)
    face: bpy.props.PointerProperty(type=HCG_FaceProperties)


# =============================================================================
# MESH GENERATION OPERATORS
# =============================================================================

class MESH_OT_hcg_generate_body(Operator):
    bl_idname = "mesh.hcg_generate_body"
    bl_label = "Generate Body"
    bl_description = "Generate the character body mesh"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        props = context.scene.hcg_character

        # Clear existing
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete(use_global=False)

        # Create base mesh
        mesh = bpy.data.meshes.new(f"{props.name}_Body")
        obj = bpy.data.objects.new(props.name, mesh)
        context.collection.objects.link(obj)

        # Generate vertices based on parameters
        bm = bmesh.new()

        height = props.body.height

        # Create body sections (simplified for add-on)
        sections = [
            (height * 0.87, props.body.shoulder_width/2, 0.11, 16),  # Shoulders
            (height * 0.82, props.body.shoulder_width/2, 0.11, 16),  # Upper chest
            (height * 0.72, props.body.chest_width/2, 0.11, 16),   # Chest
            (height * 0.55, props.body.waist_width/2, 0.10, 16),   # Waist
            (height * 0.45, props.body.hip_width/2, 0.12, 16),     # Hips
            (height * 0.42, props.body.hip_width*0.6/2, 0.09, 12), # Crotch
        ]

        rings = []
        for y, rx, rz, segs in sections:
            ring_verts = []
            for i in range(segs):
                angle = 2 * math.pi * i / segs
                x = rx * math.cos(angle)
                z = rz * math.sin(angle)
                v = bm.verts.new((x, z, y))  # Blender uses Y-up, we use Z-up
                ring_verts.append(v)
            rings.append(ring_verts)

        # Create faces between rings
        for i in range(len(rings) - 1):
            ring_a = rings[i]
            ring_b = rings[i + 1]
            n = len(ring_a)
            for j in range(n):
                j_next = (j + 1) % n
                bm.faces.new((ring_a[j], ring_a[j_next], ring_b[j_next], ring_b[j]))

        bm.to_mesh(mesh)
        bm.free()

        # Add subdivision surface
        subsurf = obj.modifiers.new(name="Subdivision", type='SUBSURF')
        subsurf.levels = 2
        subsurf.render_levels = 3

        # Smooth shading
        context.view_layer.objects.active = obj
        bpy.ops.object.shade_smooth()

        # Add material
        mat = bpy.data.materials.new(name="Skin")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (0.8, 0.6, 0.5, 1.0)
        bsdf.inputs["Subsurface"].default_value = 0.1
        bsdf.inputs["Subsurface Color"].default_value = (0.9, 0.5, 0.4, 1.0)
        obj.data.materials.append(mat)

        self.report({'INFO'}, f"Generated body for {props.name}")
        return {'FINISHED'}


class MESH_OT_hcg_add_armature(Operator):
    bl_idname = "mesh.hcg_add_armature"
    bl_label = "Add Armature"
    bl_description = "Add a basic armature for the character"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        props = context.scene.hcg_character
        height = props.body.height

        bpy.ops.object.armature_add(location=(0, 0, height * 0.42))
        armature = context.object
        armature.name = f"{props.name}_Rig"
        armature.data.display_type = 'STICK'

        bpy.ops.object.mode_set(mode='EDIT')
        edit_bones = armature.data.edit_bones

        # Clear default bone
        for bone in edit_bones:
            edit_bones.remove(bone)

        # Create bones
        bones_data = [
            ("root", (0, 0, 0), (0, 0, 0.1)),
            ("spine", (0, 0, 0.1), (0, 0, height * 0.45)),
            ("spine_upper", (0, 0, height * 0.45), (0, 0, height * 0.72)),
            ("neck", (0, 0, height * 0.72), (0, 0, height * 0.82)),
            ("head", (0, 0, height * 0.82), (0, 0, height * 0.95)),
            ("arm_L", (0, 0, height * 0.78), (props.body.shoulder_width/2, 0, height * 0.72)),
            ("forearm_L", (props.body.shoulder_width/2, 0, height * 0.72), 
             (props.body.shoulder_width/2 + props.body.arm_length * 0.4, 0, height * 0.55)),
            ("hand_L", (props.body.shoulder_width/2 + props.body.arm_length * 0.4, 0, height * 0.55),
             (props.body.shoulder_width/2 + props.body.arm_length * 0.5, 0, height * 0.50)),
            ("arm_R", (0, 0, height * 0.78), (-props.body.shoulder_width/2, 0, height * 0.72)),
            ("forearm_R", (-props.body.shoulder_width/2, 0, height * 0.72),
             (-props.body.shoulder_width/2 - props.body.arm_length * 0.4, 0, height * 0.55)),
            ("hand_R", (-props.body.shoulder_width/2 - props.body.arm_length * 0.4, 0, height * 0.55),
             (-props.body.shoulder_width/2 - props.body.arm_length * 0.5, 0, height * 0.50)),
            ("leg_L", (0, 0, height * 0.42), (props.body.hip_width * 0.25, 0, height * 0.2)),
            ("shin_L", (props.body.hip_width * 0.25, 0, height * 0.2), 
             (props.body.hip_width * 0.25, 0, 0.05)),
            ("foot_L", (props.body.hip_width * 0.25, 0, 0.05),
             (props.body.hip_width * 0.25, 0.15, 0.05)),
            ("leg_R", (0, 0, height * 0.42), (-props.body.hip_width * 0.25, 0, height * 0.2)),
            ("shin_R", (-props.body.hip_width * 0.25, 0, height * 0.2),
             (-props.body.hip_width * 0.25, 0, 0.05)),
            ("foot_R", (-props.body.hip_width * 0.25, 0, 0.05),
             (-props.body.hip_width * 0.25, 0.15, 0.05)),
        ]

        for name, head, tail in bones_data:
            bone = edit_bones.new(name)
            bone.head = head
            bone.tail = tail

        bpy.ops.object.mode_set(mode='OBJECT')

        self.report({'INFO'}, "Armature created")
        return {'FINISHED'}


class MESH_OT_hcg_export_obj(Operator):
    bl_idname = "mesh.hcg_export_obj"
    bl_label = "Export OBJ"
    bl_description = "Export character as OBJ file"
    bl_options = {'REGISTER'}

    filepath: StringProperty(subtype='FILE_PATH')

    def execute(self, context):
        bpy.ops.export_scene.obj(
            filepath=self.filepath,
            use_selection=True,
            use_materials=True
        )
        self.report({'INFO'}, f"Exported to {self.filepath}")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class MESH_OT_hcg_load_preset(Operator):
    bl_idname = "mesh.hcg_load_preset"
    bl_label = "Load Preset"
    bl_description = "Load a character preset"
    bl_options = {'REGISTER', 'UNDO'}

    preset_name: EnumProperty(
        name="Preset",
        items=[
            ('MOMIJI', "Momiji (DOA)", "Athletic female"),
            ('TIFA', "Tifa (FF7)", "Strong female"),
            ('FEMALE', "Generic Female", ""),
            ('MALE', "Generic Male", ""),
        ],
        default='MOMIJI'
    )

    def execute(self, context):
        props = context.scene.hcg_character

        presets = {
            'MOMIJI': {
                'gender': 'FEMALE', 'age': 'YOUNG', 'body_type': 'MESOMORPH',
                'ethnicity': 'ASIAN', 'height': 1.62, 'weight': 52,
                'shoulder': 0.36, 'chest': 0.30, 'waist': 0.24, 'hip': 0.34,
                'muscle': 0.7
            },
            'TIFA': {
                'gender': 'FEMALE', 'age': 'YOUNG', 'body_type': 'MESOMORPH',
                'ethnicity': 'ASIAN', 'height': 1.67, 'weight': 58,
                'shoulder': 0.38, 'chest': 0.32, 'waist': 0.25, 'hip': 0.36,
                'muscle': 0.8
            },
            'FEMALE': {
                'gender': 'FEMALE', 'age': 'YOUNG', 'body_type': 'HOURGLASS',
                'ethnicity': 'CAUCASIAN', 'height': 1.65, 'weight': 58,
                'shoulder': 0.38, 'chest': 0.32, 'waist': 0.26, 'hip': 0.36,
                'muscle': 0.3
            },
            'MALE': {
                'gender': 'MALE', 'age': 'ADULT', 'body_type': 'MESOMORPH',
                'ethnicity': 'CAUCASIAN', 'height': 1.78, 'weight': 75,
                'shoulder': 0.45, 'chest': 0.38, 'waist': 0.32, 'hip': 0.36,
                'muscle': 0.6
            },
        }

        p = presets.get(self.preset_name, presets['FEMALE'])

        props.gender = p['gender']
        props.age = p['age']
        props.body_type = p['body_type']
        props.ethnicity = p['ethnicity']
        props.body.height = p['height']
        props.body.weight = p['weight']
        props.body.shoulder_width = p['shoulder']
        props.body.chest_width = p['chest']
        props.body.waist_width = p['waist']
        props.body.hip_width = p['hip']
        props.muscle_definition = p['muscle']

        self.report({'INFO'}, f"Loaded preset: {self.preset_name}")
        return {'FINISHED'}


# =============================================================================
# PANELS
# =============================================================================

class VIEW3D_PT_hcg_main(Panel):
    bl_label = "Human Character Generator"
    bl_idname = "VIEW3D_PT_hcg_main"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Character Gen"

    def draw(self, context):
        layout = self.layout
        props = context.scene.hcg_character

        # Presets
        box = layout.box()
        box.label(text="Presets", icon='PRESET')
        row = box.row()
        row.operator("mesh.hcg_load_preset", text="Momiji").preset_name = 'MOMIJI'
        row.operator("mesh.hcg_load_preset", text="Tifa").preset_name = 'TIFA'
        row = box.row()
        row.operator("mesh.hcg_load_preset", text="Female").preset_name = 'FEMALE'
        row.operator("mesh.hcg_load_preset", text="Male").preset_name = 'MALE'

        # Basic Info
        box = layout.box()
        box.label(text="Basic Info", icon='USER')
        box.prop(props, "name")
        box.prop(props, "gender")
        box.prop(props, "age")
        box.prop(props, "body_type")
        box.prop(props, "ethnicity")
        box.prop(props, "style")

        # Body Measurements
        box = layout.box()
        box.label(text="Body", icon='ARMATURE_DATA')
        box.prop(props.body, "height")
        box.prop(props.body, "weight")
        box.prop(props.body, "shoulder_width")
        box.prop(props.body, "chest_width")
        box.prop(props.body, "waist_width")
        box.prop(props.body, "hip_width")
        box.prop(props.body, "arm_length")
        box.prop(props.body, "leg_length")
        box.prop(props, "muscle_definition", slider=True)

        # Face
        box = layout.box()
        box.label(text="Face", icon='FACE_MAPS')
        box.prop(props.face, "face_width", slider=True)
        box.prop(props.face, "face_length", slider=True)
        box.prop(props.face, "eye_size", slider=True)
        box.prop(props.face, "eye_spacing", slider=True)
        box.prop(props.face, "nose_length", slider=True)
        box.prop(props.face, "nose_width", slider=True)
        box.prop(props.face, "mouth_width", slider=True)
        box.prop(props.face, "lip_fullness", slider=True)
        box.prop(props.face, "jaw_width", slider=True)
        box.prop(props.face, "cheekbone", slider=True)

        # Actions
        box = layout.box()
        box.label(text="Actions", icon='PLAY')
        box.operator("mesh.hcg_generate_body", icon='MESH_DATA')
        box.operator("mesh.hcg_add_armature", icon='ARMATURE_DATA')
        box.operator("mesh.hcg_export_obj", icon='EXPORT')


# =============================================================================
# REGISTRATION
# =============================================================================

classes = [
    HCG_BodyProperties,
    HCG_FaceProperties,
    HCG_CharacterProperties,
    MESH_OT_hcg_generate_body,
    MESH_OT_hcg_add_armature,
    MESH_OT_hcg_export_obj,
    MESH_OT_hcg_load_preset,
    VIEW3D_PT_hcg_main,
]

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.hcg_character = bpy.props.PointerProperty(type=HCG_CharacterProperties)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.hcg_character

if __name__ == "__main__":
    register()
