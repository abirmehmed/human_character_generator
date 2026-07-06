"""
3D Preview Widget v2 - Enhanced Realistic Visualization
"""

import numpy as np
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton
from PyQt6.QtCore import Qt

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

import matplotlib
matplotlib.use('QtAgg')


class Preview3DWidget(QWidget):
    """
    Enhanced 3D mesh preview with realistic shading and better camera.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.mesh = None
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(5)

        # Matplotlib figure with dark theme
        self.figure = Figure(figsize=(8, 9), dpi=110, facecolor='#0f0f23')
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setStyleSheet("background-color: #0f0f23;")
        main_layout.addWidget(self.canvas)

        # Create 3D axis
        self.ax = self.figure.add_subplot(111, projection='3d')
        self.ax.set_facecolor('#0f0f23')

        # Better initial view
        self.ax.view_init(elev=15, azim=-60)

        # Remove grid for cleaner look
        self.ax.grid(False)

        # Style axes
        self.ax.xaxis.pane.fill = False
        self.ax.yaxis.pane.fill = False
        self.ax.zaxis.pane.fill = False
        self.ax.xaxis.pane.set_edgecolor('#1a1a3e')
        self.ax.yaxis.pane.set_edgecolor('#1a1a3e')
        self.ax.zaxis.pane.set_edgecolor('#1a1a3e')

        self.ax.set_xlabel('Width', color='#666', fontsize=8)
        self.ax.set_ylabel('Depth', color='#666', fontsize=8)
        self.ax.set_zlabel('Height', color='#666', fontsize=8)
        self.ax.tick_params(colors='#444', labelsize=6)

        # Initial empty state
        self.ax.set_title('3D Character Preview\nClick GENERATE to create', 
                         color='#888', fontsize=11, pad=15, fontweight='bold')

        self.canvas.draw()

    def set_mesh(self, mesh):
        """Update the 3D preview with a new mesh"""
        self.mesh = mesh
        self._update_plot()

    def _update_plot(self):
        if self.mesh is None:
            return

        self.ax.clear()
        self.ax.set_facecolor('#0f0f23')

        verts = np.array([[v.pos.x, v.pos.y, v.pos.z] for v in self.mesh.vertices])

        if len(verts) == 0:
            self.ax.set_title('Empty Mesh', color='#888', fontsize=11)
            self.canvas.draw()
            return

        # Enhanced color scheme for realistic look
        color_map = {
            'head': '#E8A598',      # Skin tone
            'neck': '#D4958A',      # Slightly darker skin
            'torso': '#4ECDC4',     # Teal (clothing area)
            'arm_left': '#FFEAA7',  # Light skin
            'arm_right': '#FFEAA7',
            'leg_left': '#D4A574',  # Tan
            'leg_right': '#D4A574',
            'hand_left': '#E8C4B8', # Light skin
            'hand_right': '#E8C4B8',
            'foot_left': '#C4956A', # Darker
            'foot_right': '#C4956A',
        }

        default_color = '#AAAAAA'

        # Build faces
        faces = []
        face_colors = []

        for face_indices in self.mesh.faces:
            if len(face_indices) >= 3:
                face_verts = [verts[idx] for idx in face_indices]
                faces.append(face_verts)

                color = default_color
                for group_name, group_indices in self.mesh.vertex_groups.items():
                    if any(idx in group_indices for idx in face_indices):
                        color = color_map.get(group_name, default_color)
                        break
                face_colors.append(color)

        # Create 3D polygon collection with better shading
        if faces:
            poly3d = Poly3DCollection(faces, alpha=0.95, edgecolor='#222', linewidth=0.15)
            poly3d.set_facecolors(face_colors)
            self.ax.add_collection3d(poly3d)

        # Add subtle vertex dots for wireframe feel
        self.ax.scatter(verts[:, 0], verts[:, 1], verts[:, 2], 
                       c='#555', s=0.5, alpha=0.2)

        # Calculate optimal bounds with padding
        max_range = np.array([
            verts[:, 0].max() - verts[:, 0].min(),
            verts[:, 1].max() - verts[:, 1].min(),
            verts[:, 2].max() - verts[:, 2].min()
        ]).max() / 1.8

        mid_x = (verts[:, 0].max() + verts[:, 0].min()) * 0.5
        mid_y = (verts[:, 1].max() + verts[:, 1].min()) * 0.5
        mid_z = (verts[:, 2].max() + verts[:, 2].min()) * 0.5

        self.ax.set_xlim(mid_x - max_range, mid_x + max_range)
        self.ax.set_ylim(mid_y - max_range, mid_y + max_range)
        self.ax.set_zlim(0, verts[:, 2].max() * 1.05)

        # Title with stats
        stats = self.mesh.get_stats()
        title = f"{self.mesh.name}\n{stats['vertices']} vertices  •  {stats['faces']} faces"
        self.ax.set_title(title, color='white', fontsize=12, pad=15, fontweight='bold')

        # Style
        self.ax.xaxis.pane.fill = False
        self.ax.yaxis.pane.fill = False
        self.ax.zaxis.pane.fill = False
        self.ax.xaxis.pane.set_edgecolor('#1a1a3e')
        self.ax.yaxis.pane.set_edgecolor('#1a1a3e')
        self.ax.zaxis.pane.set_edgecolor('#1a1a3e')

        self.canvas.draw()

    def reset_view(self):
        self.ax.view_init(elev=15, azim=-60)
        self.canvas.draw()

    def set_view(self, elev, azim):
        self.ax.view_init(elev=elev, azim=azim)
        self.canvas.draw()
