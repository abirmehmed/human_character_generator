"""
Human Character Generator v3 - Realistic Procedural Mesh
Advanced mesh generation with proper anatomical topology.
"""

import math
import numpy as np
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
from config import CharacterPreset, BodyMeasurements


class Vector3:
    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x, self.y, self.z = x, y, z

    def __add__(self, other):
        return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other):
        return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scalar):
        return Vector3(self.x * scalar, self.y * scalar, self.z * scalar)

    def length(self):
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)

    def normalize(self):
        l = self.length()
        if l > 0:
            return Vector3(self.x/l, self.y/l, self.z/l)
        return Vector3(0, 0, 0)

    def to_tuple(self):
        return (self.x, self.y, self.z)


class Vertex:
    def __init__(self, pos: Vector3, normal: Vector3 = None, uv: Tuple[float, float] = (0, 0)):
        self.pos = pos
        self.normal = normal or Vector3(0, 1, 0)
        self.uv = uv
        self.groups: List[str] = []
        self.index = -1


class Mesh:
    def __init__(self, name="Character"):
        self.name = name
        self.vertices: List[Vertex] = []
        self.faces: List[Tuple[int, ...]] = []
        self.vertex_groups: Dict[str, List[int]] = {}

    def add_vertex(self, pos: Vector3, group: str = "body") -> int:
        idx = len(self.vertices)
        v = Vertex(pos)
        v.index = idx
        self.vertices.append(v)

        if group not in self.vertex_groups:
            self.vertex_groups[group] = []
        self.vertex_groups[group].append(idx)
        v.groups.append(group)
        return idx

    def add_face(self, *indices: int):
        self.faces.append(tuple(indices))

    def add_triangle(self, a: int, b: int, c: int):
        self.faces.append((a, b, c))

    def add_quad(self, a: int, b: int, c: int, d: int):
        self.faces.append((a, b, c, d))

    def calculate_normals(self):
        """Calculate smooth vertex normals"""
        for v in self.vertices:
            v.normal = Vector3(0, 0, 0)

        for face in self.faces:
            if len(face) < 3:
                continue
            v0 = self.vertices[face[0]].pos
            v1 = self.vertices[face[1]].pos
            v2 = self.vertices[face[2]].pos

            e1 = Vector3(v1.x - v0.x, v1.y - v0.y, v1.z - v0.z)
            e2 = Vector3(v2.x - v0.x, v2.y - v0.y, v2.z - v0.z)

            # Cross product
            nx = e1.y * e2.z - e1.z * e2.y
            ny = e1.z * e2.x - e1.x * e2.z
            nz = e1.x * e2.y - e1.y * e2.x

            l = math.sqrt(nx**2 + ny**2 + nz**2)
            if l > 0:
                nx, ny, nz = nx/l, ny/l, nz/l

            for idx in face:
                self.vertices[idx].normal.x += nx
                self.vertices[idx].normal.y += ny
                self.vertices[idx].normal.z += nz

        for v in self.vertices:
            l = math.sqrt(v.normal.x**2 + v.normal.y**2 + v.normal.z**2)
            if l > 0:
                v.normal.x /= l
                v.normal.y /= l
                v.normal.z /= l

    def get_stats(self):
        if not self.vertices:
            return {"vertices": 0, "faces": 0, "groups": [], "bounds": None}

        xs = [v.pos.x for v in self.vertices]
        ys = [v.pos.y for v in self.vertices]
        zs = [v.pos.z for v in self.vertices]

        return {
            "vertices": len(self.vertices),
            "faces": len(self.faces),
            "groups": list(self.vertex_groups.keys()),
            "bounds": {
                "min": (min(xs), min(ys), min(zs)),
                "max": (max(xs), max(ys), max(zs)),
                "center": ((min(xs)+max(xs))/2, (min(ys)+max(ys))/2, (min(zs)+max(zs))/2)
            }
        }


class RealisticHumanBuilder:
    """
    Builds a realistic human character mesh with proper topology.
    Uses anatomical proportions and smooth transitions.
    """

    def __init__(self, preset: CharacterPreset):
        self.preset = preset
        self.mesh = Mesh(preset.name)
        self.b = preset.build_measurements()
        self.height = self.b.height

        # Calculate all key heights from ground up
        self._calculate_proportions()

    def _calculate_proportions(self):
        """Calculate realistic body proportions"""
        b = self.b
        h = self.height

        # Standard proportions (from ground up)
        # Head is ~1/8 of total height
        self.head_height = h * 0.125
        self.head_width = self.head_height * 0.75
        self.head_depth = self.head_height * 0.85

        # Neck
        self.neck_height = h * 0.05
        self.neck_width = self.head_width * 0.45

        # Torso (shoulder to hip)
        self.torso_height = h * 0.30

        # Shoulders
        self.shoulder_y = h - self.head_height - self.neck_height
        self.shoulder_width = b.shoulder_width

        # Chest
        self.chest_y = self.shoulder_y - self.torso_height * 0.35
        self.chest_width = b.chest_width
        self.chest_depth = b.chest_depth

        # Waist (narrowest point)
        self.waist_y = self.shoulder_y - self.torso_height * 0.55
        self.waist_width = b.waist_width
        self.waist_depth = b.waist_depth

        # Hips (widest point)
        self.hip_y = self.shoulder_y - self.torso_height
        self.hip_width = b.hip_width
        self.hip_depth = b.hip_depth

        # Legs
        self.leg_length = h * 0.47
        self.thigh_length = self.leg_length * 0.55
        self.calf_length = self.leg_length * 0.45

        self.knee_y = self.hip_y - self.thigh_length
        self.ankle_y = self.knee_y - self.calf_length
        self.foot_length = h * 0.045

        # Arms
        self.arm_length = h * 0.35
        self.upper_arm_length = self.arm_length * 0.45
        self.forearm_length = self.arm_length * 0.40
        self.hand_length = self.arm_length * 0.15

        self.elbow_y = self.shoulder_y - self.upper_arm_length
        self.wrist_y = self.elbow_y - self.forearm_length

        print(f"  Body proportions calculated for {self.preset.name}:")
        print(f"    Total height: {h:.3f}m")
        print(f"    Head: {self.head_height:.3f}m")
        print(f"    Torso: {self.torso_height:.3f}m")
        print(f"    Legs: {self.leg_length:.3f}m")
        print(f"    Arms: {self.arm_length:.3f}m")

    def build(self) -> Mesh:
        """Build complete character"""
        self._build_head()
        self._build_neck()
        self._build_torso()
        self._build_arms()
        self._build_legs()
        self._build_hands()
        self._build_feet()
        self.mesh.calculate_normals()
        return self.mesh

    def _create_ellipse_ring(self, center: Vector3, rx: float, rz: float, 
                             segments: int = 16, group: str = "body") -> List[int]:
        """Create an elliptical ring of vertices"""
        indices = []
        for i in range(segments):
            angle = 2 * math.pi * i / segments
            x = center.x + rx * math.cos(angle)
            z = center.z + rz * math.sin(angle)
            idx = self.mesh.add_vertex(Vector3(x, center.y, z), group)
            indices.append(idx)
        return indices

    def _bridge_rings(self, ring1: List[int], ring2: List[int]):
        """Create quads between two rings"""
        n = min(len(ring1), len(ring2))
        for i in range(n):
            i_next = (i + 1) % n
            self.mesh.add_quad(ring1[i], ring1[i_next], ring2[i_next], ring2[i])

    def _build_head(self):
        """Build realistic head with proper shape"""
        cx, cy, cz = 0, self.height - self.head_height * 0.5, 0
        rx, ry, rz = self.head_width * 0.5, self.head_height * 0.5, self.head_depth * 0.5

        # Create head as modified ellipsoid (slightly flattened at back)
        lat_segments = 10
        lon_segments = 16

        rings = []
        for i in range(lat_segments + 1):
            phi = math.pi * i / lat_segments
            y = cy + ry * math.cos(phi)

            # Modify shape: slightly wider at cheeks, narrower at chin
            shape_factor = 1.0
            if i > lat_segments * 0.6:  # Lower face
                shape_factor = 0.85 + 0.15 * math.sin(phi)

            ring_rx = rx * math.sin(phi) * shape_factor
            ring_rz = rz * math.sin(phi)

            ring = self._create_ellipse_ring(Vector3(cx, y, cz), ring_rx, ring_rz, 
                                             lon_segments, "head")
            rings.append(ring)

        # Bridge rings
        for i in range(len(rings) - 1):
            self._bridge_rings(rings[i], rings[i + 1])

    def _build_neck(self):
        """Build neck with slight taper"""
        top_y = self.height - self.head_height
        bottom_y = self.shoulder_y

        top_ring = self._create_ellipse_ring(
            Vector3(0, top_y, 0), self.neck_width * 0.4, self.neck_width * 0.35, 12, "neck"
        )
        mid_ring = self._create_ellipse_ring(
            Vector3(0, (top_y + bottom_y) * 0.5, 0), self.neck_width * 0.45, self.neck_width * 0.4, 12, "neck"
        )
        bottom_ring = self._create_ellipse_ring(
            Vector3(0, bottom_y, 0), self.neck_width * 0.5, self.neck_width * 0.45, 12, "neck"
        )

        self._bridge_rings(top_ring, mid_ring)
        self._bridge_rings(mid_ring, bottom_ring)

    def _build_torso(self):
        """Build torso with hourglass/athletic shape"""
        b = self.b

        # Define cross-sections with smooth transitions
        sections = [
            # (y, width_x, depth_z, segments, group)
            (self.shoulder_y, self.shoulder_width * 0.5, b.chest_depth * 0.5, 20, "torso"),
            (self.chest_y, self.chest_width * 0.5, self.chest_depth * 0.5, 20, "torso"),
            (self.waist_y, self.waist_width * 0.5, self.waist_depth * 0.5, 20, "torso"),
            (self.hip_y, self.hip_width * 0.5, self.hip_depth * 0.5, 20, "torso"),
        ]

        # Add more intermediate sections for smoother shape
        smooth_sections = []
        for i in range(len(sections) - 1):
            y1, w1, d1, segs, g = sections[i]
            y2, w2, d2, _, _ = sections[i + 1]

            # Add original section
            smooth_sections.append((y1, w1, d1, segs, g))

            # Add intermediate section for smoother transition
            y_mid = (y1 + y2) * 0.5
            w_mid = (w1 + w2) * 0.5
            d_mid = (d1 + d2) * 0.5
            smooth_sections.append((y_mid, w_mid, d_mid, segs, g))

        # Add last section
        smooth_sections.append(sections[-1])

        # Build rings and bridge
        prev_ring = None
        for y, wx, dz, segs, group in smooth_sections:
            ring = self._create_ellipse_ring(Vector3(0, y, 0), wx, dz, segs, group)
            if prev_ring:
                self._bridge_rings(prev_ring, ring)
            prev_ring = ring

    def _build_arms(self):
        """Build arms with proper muscle shape"""
        b = self.b

        for side in [-1, 1]:
            side_name = "left" if side == -1 else "right"
            shoulder_x = side * self.shoulder_width * 0.45

            # Upper arm (tapers slightly, then widens at elbow)
            segs = 12

            # Shoulder joint
            shoulder_ring = self._create_ellipse_ring(
                Vector3(shoulder_x, self.shoulder_y, 0),
                b.chest_width * 0.12, b.chest_depth * 0.12, segs, f"arm_{side_name}"
            )

            # Upper arm mid (slightly wider for muscle)
            upper_mid_y = (self.shoulder_y + self.elbow_y) * 0.5
            upper_mid_ring = self._create_ellipse_ring(
                Vector3(shoulder_x, upper_mid_y, 0),
                b.chest_width * 0.10, b.chest_depth * 0.10, segs, f"arm_{side_name}"
            )

            # Elbow
            elbow_ring = self._create_ellipse_ring(
                Vector3(shoulder_x, self.elbow_y, 0),
                b.chest_width * 0.09, b.chest_depth * 0.09, segs, f"arm_{side_name}"
            )

            self._bridge_rings(shoulder_ring, upper_mid_ring)
            self._bridge_rings(upper_mid_ring, elbow_ring)

            # Forearm (tapers to wrist)
            forearm_mid_y = (self.elbow_y + self.wrist_y) * 0.5
            forearm_mid_ring = self._create_ellipse_ring(
                Vector3(shoulder_x, forearm_mid_y, 0),
                b.chest_width * 0.08, b.chest_depth * 0.08, segs, f"arm_{side_name}"
            )

            wrist_ring = self._create_ellipse_ring(
                Vector3(shoulder_x, self.wrist_y, 0),
                b.chest_width * 0.06, b.chest_depth * 0.06, segs, f"arm_{side_name}"
            )

            self._bridge_rings(elbow_ring, forearm_mid_ring)
            self._bridge_rings(forearm_mid_ring, wrist_ring)

    def _build_legs(self):
        """Build legs with thigh/calf muscle shape"""
        b = self.b

        for side in [-1, 1]:
            side_name = "left" if side == -1 else "right"
            hip_x = side * self.hip_width * 0.25
            segs = 14

            # Hip joint
            hip_ring = self._create_ellipse_ring(
                Vector3(hip_x, self.hip_y, 0),
                b.hip_width * 0.20, b.hip_depth * 0.20, segs, f"leg_{side_name}"
            )

            # Thigh upper (widest part)
            thigh_upper_y = self.hip_y - self.thigh_length * 0.25
            thigh_upper_ring = self._create_ellipse_ring(
                Vector3(hip_x, thigh_upper_y, 0),
                b.hip_width * 0.18, b.hip_depth * 0.18, segs, f"leg_{side_name}"
            )

            # Thigh lower
            thigh_lower_y = self.hip_y - self.thigh_length * 0.75
            thigh_lower_ring = self._create_ellipse_ring(
                Vector3(hip_x, thigh_lower_y, 0),
                b.hip_width * 0.15, b.hip_depth * 0.15, segs, f"leg_{side_name}"
            )

            # Knee
            knee_ring = self._create_ellipse_ring(
                Vector3(hip_x, self.knee_y, 0),
                b.hip_width * 0.12, b.hip_depth * 0.12, segs, f"leg_{side_name}"
            )

            self._bridge_rings(hip_ring, thigh_upper_ring)
            self._bridge_rings(thigh_upper_ring, thigh_lower_ring)
            self._bridge_rings(thigh_lower_ring, knee_ring)

            # Calf (wider at calf muscle, then tapers)
            calf_y = self.knee_y - self.calf_length * 0.4
            calf_ring = self._create_ellipse_ring(
                Vector3(hip_x, calf_y, 0),
                b.hip_width * 0.11, b.hip_depth * 0.11, segs, f"leg_{side_name}"
            )

            # Ankle
            ankle_ring = self._create_ellipse_ring(
                Vector3(hip_x, self.ankle_y, 0),
                b.hip_width * 0.08, b.hip_depth * 0.08, segs, f"leg_{side_name}"
            )

            self._bridge_rings(knee_ring, calf_ring)
            self._bridge_rings(calf_ring, ankle_ring)

    def _build_hands(self):
        """Build simplified hands"""
        b = self.b

        for side in [-1, 1]:
            side_name = "left" if side == -1 else "right"
            shoulder_x = side * self.shoulder_width * 0.45

            # Palm
            palm_y = self.wrist_y - self.hand_length * 0.4
            palm_ring = self._create_ellipse_ring(
                Vector3(shoulder_x, palm_y, 0),
                b.chest_width * 0.06, b.chest_depth * 0.04, 8, f"hand_{side_name}"
            )

            wrist_ring = self._create_ellipse_ring(
                Vector3(shoulder_x, self.wrist_y, 0),
                b.chest_width * 0.065, b.chest_depth * 0.045, 8, f"hand_{side_name}"
            )

            self._bridge_rings(wrist_ring, palm_ring)

            # Fingers (simplified as small extensions)
            for finger in range(4):
                finger_y = palm_y - self.hand_length * 0.3
                finger_x = shoulder_x + (finger - 1.5) * 0.012 * side

                finger_ring = self._create_ellipse_ring(
                    Vector3(finger_x, finger_y, 0),
                    0.008, 0.008, 6, f"hand_{side_name}"
                )
                self._bridge_rings(palm_ring, finger_ring)

    def _build_feet(self):
        """Build simplified feet"""
        b = self.b

        for side in [-1, 1]:
            side_name = "left" if side == -1 else "right"
            hip_x = side * self.hip_width * 0.25

            # Foot (flattened ellipse)
            foot_z = self.foot_length * 0.4
            foot_ring = self._create_ellipse_ring(
                Vector3(hip_x, self.ankle_y, foot_z),
                b.hip_width * 0.07, b.hip_width * 0.12, 10, f"foot_{side_name}"
            )

            ankle_ring = self._create_ellipse_ring(
                Vector3(hip_x, self.ankle_y, 0),
                b.hip_width * 0.08, b.hip_depth * 0.08, 10, f"foot_{side_name}"
            )

            self._bridge_rings(ankle_ring, foot_ring)


class MeshExporter:
    """Export mesh to various formats"""

    @staticmethod
    def export_obj(mesh: Mesh, filepath: str):
        with open(filepath, 'w') as f:
            f.write("# Human Character Generator v3\n")
            f.write(f"# {mesh.name}\n")
            f.write(f"# Vertices: {len(mesh.vertices)}\n")
            f.write(f"# Faces: {len(mesh.faces)}\n\n")

            # Vertices
            for v in mesh.vertices:
                f.write(f"v {v.pos.x:.6f} {v.pos.y:.6f} {v.pos.z:.6f}\n")

            # Normals
            for v in mesh.vertices:
                f.write(f"vn {v.normal.x:.6f} {v.normal.y:.6f} {v.normal.z:.6f}\n")

            # Faces with vertex groups
            for group_name, indices in mesh.vertex_groups.items():
                f.write(f"\ng {group_name}\n")
                for face in mesh.faces:
                    if any(v in indices for v in face):
                        if len(face) == 3:
                            f.write(f"f {face[0]+1}//{face[0]+1} {face[1]+1}//{face[1]+1} {face[2]+1}//{face[2]+1}\n")
                        elif len(face) == 4:
                            f.write(f"f {face[0]+1}//{face[0]+1} {face[1]+1}//{face[1]+1} {face[2]+1}//{face[2]+1} {face[3]+1}//{face[3]+1}\n")

        print(f"[EXPORT] OBJ: {filepath}")
        return filepath

    @staticmethod
    def export_blend_script(mesh: Mesh, preset, filepath: str):
        lines = []
        lines.append('import bpy')
        lines.append('import bmesh')
        lines.append('import math')
        lines.append('')
        lines.append(f'print("Loading character: {preset.name}...")')
        lines.append('')
        lines.append('# Clear scene')
        lines.append("bpy.ops.object.select_all(action='SELECT')")
        lines.append("bpy.ops.object.delete(use_global=False)")
        lines.append('')
        lines.append('# Create mesh')
        lines.append(f'mesh_data = bpy.data.meshes.new("{preset.name}_Mesh")')
        lines.append(f'obj = bpy.data.objects.new("{preset.name}", mesh_data)')
        lines.append('bpy.context.collection.objects.link(obj)')
        lines.append('')
        lines.append('# Vertices')
        lines.append('verts = [')

        for v in mesh.vertices:
            lines.append(f'    ({v.pos.x:.6f}, {v.pos.y:.6f}, {v.pos.z:.6f}),')

        lines.append('    ]')
        lines.append('')
        lines.append('# Faces')
        lines.append('faces = [')
        for face in mesh.faces:
            lines.append(f'    {face},')
        lines.append('    ]')
        lines.append('')
        lines.append('# Build mesh')
        lines.append('mesh_data.from_pydata(verts, [], faces)')
        lines.append('mesh_data.update()')
        lines.append('')
        lines.append('# Add vertex groups')

        for group_name, indices in mesh.vertex_groups.items():
            lines.append(f'vg = obj.vertex_groups.new(name="{group_name}")')
            for idx in indices:
                lines.append(f"vg.add([{idx}], 1.0, 'REPLACE')")

        lines.append('')
        lines.append('# Add subdivision surface')
        lines.append('subsurf = obj.modifiers.new(name="Subdivision", type="SUBSURF")')
        lines.append('subsurf.levels = 2')
        lines.append('subsurf.render_levels = 3')
        lines.append('')
        lines.append('# Smooth shading')
        lines.append('bpy.context.view_layer.objects.active = obj')
        lines.append('bpy.ops.object.shade_smooth()')
        lines.append('')
        lines.append('# Add skin material')
        lines.append('mat = bpy.data.materials.new(name="Skin_Material")')
        lines.append('mat.use_nodes = True')
        lines.append('bsdf = mat.node_tree.nodes["Principled BSDF"]')
        lines.append('bsdf.inputs["Base Color"].default_value = (0.76, 0.55, 0.45, 1.0)')
        lines.append('bsdf.inputs["Subsurface"].default_value = 0.15')
        lines.append('bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.4, 0.1)')
        lines.append('bsdf.inputs["Subsurface Color"].default_value = (0.9, 0.5, 0.4, 1.0)')
        lines.append('bsdf.inputs["Roughness"].default_value = 0.4')
        lines.append('obj.data.materials.append(mat)')
        lines.append('')
        lines.append('# Create armature')
        lines.append('bpy.ops.object.armature_add(location=(0, 0, 0))')
        lines.append('armature = bpy.context.object')
        lines.append(f'armature.name = "{preset.name}_Rig"')
        lines.append("armature.data.display_type = 'STICK'")
        lines.append('')
        lines.append('# Enter edit mode')
        lines.append("bpy.ops.object.mode_set(mode='EDIT')")
        lines.append('edit_bones = armature.data.edit_bones')
        lines.append('for bone in edit_bones:')
        lines.append('    edit_bones.remove(bone)')
        lines.append('')
        lines.append('# Define bones with proper proportions')

        h = preset.measurements.height
        lines.append(f'# Character height: {h:.2f}m')
        lines.append('bones = [')
        lines.append(f'    ("root", (0, 0, 0), (0, 0, {h*0.05:.3f})),')
        lines.append(f'    ("spine", (0, 0, {h*0.05:.3f}), (0, 0, {h*0.45:.3f})),')
        lines.append(f'    ("spine_upper", (0, 0, {h*0.45:.3f}), (0, 0, {h*0.70:.3f})),')
        lines.append(f'    ("neck", (0, 0, {h*0.70:.3f}), (0, 0, {h*0.82:.3f})),')
        lines.append(f'    ("head", (0, 0, {h*0.82:.3f}), (0, 0, {h:.3f})),')
        lines.append(f'    ("arm_L", (0, {h*0.15:.3f}, {h*0.75:.3f}), ({h*0.18:.3f}, {h*0.15:.3f}, {h*0.72:.3f})),')
        lines.append(f'    ("forearm_L", ({h*0.18:.3f}, {h*0.15:.3f}, {h*0.72:.3f}), ({h*0.30:.3f}, {h*0.15:.3f}, {h*0.55:.3f})),')
        lines.append(f'    ("arm_R", (0, {-h*0.15:.3f}, {h*0.75:.3f}), ({h*0.18:.3f}, {-h*0.15:.3f}, {h*0.72:.3f})),')
        lines.append(f'    ("forearm_R", ({h*0.18:.3f}, {-h*0.15:.3f}, {h*0.72:.3f}), ({h*0.30:.3f}, {-h*0.15:.3f}, {h*0.55:.3f})),')
        lines.append(f'    ("leg_L", (0, {h*0.08:.3f}, {h*0.42:.3f}), (0, {h*0.08:.3f}, {h*0.10:.3f})),')
        lines.append(f'    ("leg_R", (0, {-h*0.08:.3f}, {h*0.42:.3f}), (0, {-h*0.08:.3f}, {h*0.10:.3f})),')
        lines.append(']')
        lines.append('')
        lines.append('for name, head, tail in bones:')
        lines.append('    bone = edit_bones.new(name)')
        lines.append('    bone.head = head')
        lines.append('    bone.tail = tail')
        lines.append('')
        lines.append("bpy.ops.object.mode_set(mode='OBJECT')")
        lines.append('')
        lines.append('# Parent mesh to armature')
        lines.append('obj.parent = armature')
        lines.append("obj.parent_type = 'ARMATURE'")
        lines.append('')
        lines.append('print("Character created successfully!")')
        lines.append(f'print(f"Vertices: {len(mesh.vertices)}, Faces: {len(mesh.faces)}")')

        with open(filepath, 'w') as f:
            f.write('\n'.join(lines))

        print(f"[EXPORT] Blender Script: {filepath}")
        return filepath
