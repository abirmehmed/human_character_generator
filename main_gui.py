"""
Human Character Generator - PyQt6 GUI
Main application window with real-time preview and export.
"""

import sys
import os
import json
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QSlider, QSpinBox, QDoubleSpinBox,
    QGroupBox, QTabWidget, QScrollArea, QFileDialog, QMessageBox,
    QProgressBar, QStatusBar, QSplitter, QTextEdit, QLineEdit, QFrame
)
from preview_3d import Preview3DWidget
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QColor, QPalette, QIcon

# Import our modules
from config import (
    Gender, AgeGroup, BodyType, Ethnicity,
    CharacterPreset, BodyMeasurements, FaceFeatures, PRESETS
)
from mesh_generator import RealisticHumanBuilder, MeshExporter, Mesh


class GenerationThread(QThread):
    finished = pyqtSignal(object)
    progress = pyqtSignal(int)

    def __init__(self, preset):
        super().__init__()
        self.preset = preset

    def run(self):
        try:
            self.progress.emit(10)
            builder = RealisticHumanBuilder(self.preset)
            self.progress.emit(30)
            mesh = builder.build()
            self.progress.emit(100)
            self.finished.emit(mesh)
        except Exception as e:
            self.finished.emit(e)


# Preview3DWidget is imported from preview_3d.py


class CharacterGeneratorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Human Character Generator - 3D Character Creator")
        self.setMinimumSize(1200, 800)

        self.current_preset = CharacterPreset()
        self.current_mesh = None
        self.export_dir = str(Path.home() / "Documents" / "CharacterExports")
        os.makedirs(self.export_dir, exist_ok=True)

        self.init_ui()
        self.apply_dark_theme()
        # Delay preset loading to avoid signal issues during init
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(100, lambda: self.load_preset("momiji"))

    def init_ui(self):
        # Central widget with splitter
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left panel: Controls
        left_panel = self.create_control_panel()
        splitter.addWidget(left_panel)

        # Right panel: Preview & Export
        right_panel = self.create_preview_panel()
        splitter.addWidget(right_panel)

        splitter.setSizes([400, 800])
        main_layout.addWidget(splitter)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready - Select a preset or customize parameters")

    def create_control_panel(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMaximumWidth(450)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(15)

        # Title
        title = QLabel("Character Parameters")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ff6b6b;")
        layout.addWidget(title)

        # Preset selector
        preset_group = QGroupBox("Quick Presets")
        preset_layout = QVBoxLayout()

        self.preset_combo = QComboBox()
        self.preset_combo.addItems([
            "Momiji (DOA Style)",
            "Tifa (FF7 Style)",
            "Generic Female",
            "Generic Male",
            "Custom"
        ])
        self.preset_combo.currentTextChanged.connect(self.on_preset_changed)
        preset_layout.addWidget(self.preset_combo)

        preset_group.setLayout(preset_layout)
        layout.addWidget(preset_group)

        # Tabs for different parameter categories
        tabs = QTabWidget()

        # Tab 1: Basic Info
        basic_tab = QWidget()
        basic_layout = QVBoxLayout(basic_tab)

        # Name
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Name:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Character name...")
        name_layout.addWidget(self.name_input)
        basic_layout.addLayout(name_layout)

        # Gender
        gender_layout = QHBoxLayout()
        gender_layout.addWidget(QLabel("Gender:"))
        self.gender_combo = QComboBox()
        self.gender_combo.addItems(["Female", "Male", "Androgynous"])
        gender_layout.addWidget(self.gender_combo)
        basic_layout.addLayout(gender_layout)

        # Age
        age_layout = QHBoxLayout()
        age_layout.addWidget(QLabel("Age Group:"))
        self.age_combo = QComboBox()
        self.age_combo.addItems(["Child", "Teen", "Young Adult", "Adult", "Middle Aged", "Elderly"])
        age_layout.addWidget(self.age_combo)
        basic_layout.addLayout(age_layout)

        # Body Type
        body_layout = QHBoxLayout()
        body_layout.addWidget(QLabel("Body Type:"))
        self.body_combo = QComboBox()
        self.body_combo.addItems([
            "Ectomorph (Slim)",
            "Mesomorph (Athletic)",
            "Endomorph (Soft)",
            "Hourglass (Curvy)",
            "Pear (Wide Hips)",
            "Inverted Triangle (Broad Shoulders)"
        ])
        body_layout.addWidget(self.body_combo)
        basic_layout.addLayout(body_layout)

        # Ethnicity
        eth_layout = QHBoxLayout()
        eth_layout.addWidget(QLabel("Ethnicity:"))
        self.ethnicity_combo = QComboBox()
        self.ethnicity_combo.addItems(["Caucasian", "Asian", "African", "Latino", "Mixed"])
        eth_layout.addWidget(self.ethnicity_combo)
        basic_layout.addLayout(eth_layout)

        # Style
        style_layout = QHBoxLayout()
        style_layout.addWidget(QLabel("Style:"))
        self.style_combo = QComboBox()
        self.style_combo.addItems(["Realistic", "Stylized", "Anime"])
        style_layout.addWidget(self.style_combo)
        basic_layout.addLayout(style_layout)

        basic_layout.addStretch()
        tabs.addTab(basic_tab, "Basic")

        # Tab 2: Body Measurements
        body_tab = QWidget()
        body_scroll = QScrollArea()
        body_scroll.setWidgetResizable(True)
        body_container = QWidget()
        body_measure_layout = QVBoxLayout(body_container)

        self.body_sliders = {}

        measurements = [
            ("Height (m)", 1.0, 2.2, 1.65, "height"),
            ("Weight (kg)", 30.0, 150.0, 58.0, "weight"),
            ("Shoulder Width", 0.2, 0.6, 0.38, "shoulder_width"),
            ("Chest Width", 0.2, 0.5, 0.32, "chest_width"),
            ("Waist Width", 0.15, 0.45, 0.26, "waist_width"),
            ("Hip Width", 0.2, 0.55, 0.36, "hip_width"),
            ("Arm Length", 0.4, 1.0, 0.70, "arm_length"),
            ("Leg Length", 0.5, 1.2, 0.85, "leg_length"),
            ("Muscle Definition", 0.0, 1.0, 0.5, "muscle"),
        ]

        for label, min_val, max_val, default, key in measurements:
            slider_layout = QHBoxLayout()
            slider_layout.addWidget(QLabel(label))

            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setRange(int(min_val * 100), int(max_val * 100))
            slider.setValue(int(default * 100))
            slider_layout.addWidget(slider)

            value_label = QLabel(f"{default:.2f}")
            value_label.setMinimumWidth(50)
            slider_layout.addWidget(value_label)

            slider.valueChanged.connect(lambda v, l=value_label: l.setText(f"{v/100:.2f}"))
            self.body_sliders[key] = (slider, value_label)

            body_measure_layout.addLayout(slider_layout)

        body_measure_layout.addStretch()
        body_scroll.setWidget(body_container)
        body_tab_layout = QVBoxLayout(body_tab)
        body_tab_layout.addWidget(body_scroll)
        tabs.addTab(body_tab, "Body")

        # Tab 3: Face Features
        face_tab = QWidget()
        face_layout = QVBoxLayout(face_tab)

        self.face_sliders = {}
        face_features = [
            ("Face Width", 0.5, 1.5, 1.0, "face_width"),
            ("Face Length", 0.5, 1.5, 1.0, "face_length"),
            ("Jaw Width", 0.5, 1.5, 1.0, "jaw_width"),
            ("Eye Size", 0.5, 1.5, 1.0, "eye_size"),
            ("Eye Spacing", 0.5, 1.5, 1.0, "eye_spacing"),
            ("Nose Length", 0.5, 1.5, 1.0, "nose_length"),
            ("Nose Width", 0.5, 1.5, 1.0, "nose_width"),
            ("Mouth Width", 0.5, 1.5, 1.0, "mouth_width"),
            ("Lip Fullness", 0.5, 1.5, 1.0, "lip_fullness"),
            ("Cheekbone Prominence", 0.5, 1.5, 1.0, "cheekbone"),
        ]

        for label, min_val, max_val, default, key in face_features:
            slider_layout = QHBoxLayout()
            slider_layout.addWidget(QLabel(label))

            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setRange(int(min_val * 100), int(max_val * 100))
            slider.setValue(int(default * 100))
            slider_layout.addWidget(slider)

            value_label = QLabel(f"{default:.2f}")
            value_label.setMinimumWidth(50)
            slider_layout.addWidget(value_label)

            slider.valueChanged.connect(lambda v, l=value_label: l.setText(f"{v/100:.2f}"))
            self.face_sliders[key] = (slider, value_label)

            face_layout.addLayout(slider_layout)

        face_layout.addStretch()
        tabs.addTab(face_tab, "Face")

        layout.addWidget(tabs)

        # Generate button
        self.generate_btn = QPushButton("GENERATE CHARACTER")
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff6b6b;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 15px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #ff5252;
            }
            QPushButton:pressed {
                background-color: #e04040;
            }
            QPushButton:disabled {
                background-color: #555;
                color: #888;
            }
        """)
        self.generate_btn.clicked.connect(self.generate_character)
        layout.addWidget(self.generate_btn)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #444;
                border-radius: 5px;
                text-align: center;
                color: white;
            }
            QProgressBar::chunk {
                background-color: #ff6b6b;
            }
        """)
        layout.addWidget(self.progress_bar)

        layout.addStretch()
        scroll.setWidget(container)
        return scroll

    def create_preview_panel(self):
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)

        # Preview area
        preview_title = QLabel("3D Preview - Rotate with Mouse")
        preview_title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        preview_title.setStyleSheet("color: #4ecdc4;")
        layout.addWidget(preview_title)

        # Create preview widget FIRST (before buttons reference it)
        self.preview = Preview3DWidget()
        self.preview.setMinimumHeight(400)
        layout.addWidget(self.preview)

        # View buttons (now self.preview exists)
        view_layout = QHBoxLayout()

        front_btn = QPushButton("Front")
        front_btn.setStyleSheet("background-color: #2a2a4a; color: #eee; padding: 5px; border-radius: 4px;")
        front_btn.clicked.connect(lambda: self.preview.set_view(0, -90))
        view_layout.addWidget(front_btn)

        side_btn = QPushButton("Side")
        side_btn.setStyleSheet("background-color: #2a2a4a; color: #eee; padding: 5px; border-radius: 4px;")
        side_btn.clicked.connect(lambda: self.preview.set_view(0, 0))
        view_layout.addWidget(side_btn)

        top_btn = QPushButton("Top")
        top_btn.setStyleSheet("background-color: #2a2a4a; color: #eee; padding: 5px; border-radius: 4px;")
        top_btn.clicked.connect(lambda: self.preview.set_view(90, -90))
        view_layout.addWidget(top_btn)

        back_btn = QPushButton("Back")
        back_btn.setStyleSheet("background-color: #2a2a4a; color: #eee; padding: 5px; border-radius: 4px;")
        back_btn.clicked.connect(lambda: self.preview.set_view(0, 90))
        view_layout.addWidget(back_btn)

        reset_btn = QPushButton("Reset View")
        reset_btn.setStyleSheet("background-color: #e94560; color: white; padding: 5px; border-radius: 4px;")
        reset_btn.clicked.connect(self.preview.reset_view)
        view_layout.addWidget(reset_btn)

        layout.addLayout(view_layout)

        # Export section
        export_group = QGroupBox("Export Options")
        export_layout = QVBoxLayout()

        # Export path
        path_layout = QHBoxLayout()
        self.export_path_label = QLabel(f"Export to: {self.export_dir}")
        self.export_path_label.setWordWrap(True)
        path_layout.addWidget(self.export_path_label)

        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self.browse_export_dir)
        path_layout.addWidget(browse_btn)
        export_layout.addLayout(path_layout)

        # Export buttons
        btn_layout = QHBoxLayout()

        self.export_obj_btn = QPushButton("Export OBJ")
        self.export_obj_btn.setStyleSheet("""
            QPushButton {
                background-color: #4ecdc4;
                color: white;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #3dbdb5; }
        """)
        self.export_obj_btn.clicked.connect(self.export_obj)
        self.export_obj_btn.setEnabled(False)
        btn_layout.addWidget(self.export_obj_btn)

        self.export_blend_btn = QPushButton("Export Blender Script")
        self.export_blend_btn.setStyleSheet("""
            QPushButton {
                background-color: #f7b731;
                color: #222;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #e5a820; }
        """)
        self.export_blend_btn.clicked.connect(self.export_blend)
        self.export_blend_btn.setEnabled(False)
        btn_layout.addWidget(self.export_blend_btn)

        self.export_fbx_btn = QPushButton("Export FBX Script")
        self.export_fbx_btn.setStyleSheet("""
            QPushButton {
                background-color: #a55eea;
                color: white;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #9448d8; }
        """)
        self.export_fbx_btn.clicked.connect(self.export_fbx)
        self.export_fbx_btn.setEnabled(False)
        btn_layout.addWidget(self.export_fbx_btn)

        export_layout.addLayout(btn_layout)
        export_group.setLayout(export_layout)
        layout.addWidget(export_group)

        # Info panel
        info_group = QGroupBox("Character Info")
        info_layout = QVBoxLayout()
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        self.info_text.setMaximumHeight(150)
        self.info_text.setStyleSheet("""
            QTextEdit {
                background-color: #1a1a2e;
                color: #eee;
                border: 1px solid #444;
                border-radius: 5px;
            }
        """)
        info_layout.addWidget(self.info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        layout.addStretch()
        return panel

    def apply_dark_theme(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0f0f1a;
            }
            QWidget {
                background-color: #16213e;
                color: #eee;
                font-family: 'Segoe UI', Arial;
                font-size: 12px;
            }
            QGroupBox {
                border: 2px solid #4a4a6a;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
                color: #4ecdc4;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QTabWidget::pane {
                border: 2px solid #4a4a6a;
                border-radius: 5px;
                background-color: #1a1a2e;
            }
            QTabBar::tab {
                background-color: #2a2a4a;
                color: #aaa;
                padding: 8px 16px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            QTabBar::tab:selected {
                background-color: #4a4a6a;
                color: #fff;
            }
            QSlider::groove:horizontal {
                height: 8px;
                background: #2a2a4a;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #ff6b6b;
                width: 18px;
                height: 18px;
                margin: -5px 0;
                border-radius: 9px;
            }
            QSlider::sub-page:horizontal {
                background: #ff6b6b;
                border-radius: 4px;
            }
            QComboBox {
                background-color: #2a2a4a;
                border: 1px solid #4a4a6a;
                border-radius: 5px;
                padding: 5px;
                min-width: 150px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #2a2a4a;
                color: #eee;
                selection-background-color: #ff6b6b;
            }
            QScrollArea {
                border: none;
            }
            QTextEdit {
                background-color: #1a1a2e;
                border: 1px solid #4a4a6a;
                border-radius: 5px;
            }
        """)

    def on_preset_changed(self, text):
        preset_map = {
            "Momiji (DOA Style)": "momiji",
            "Tifa (FF7 Style)": "tifa",
            "Generic Female": "generic_female",
            "Generic Male": "generic_male",
        }
        key = preset_map.get(text)
        if key:
            self.load_preset(key)
        else:
            # "Custom" selected - reset to defaults
            self.name_input.setText("Custom Character")
            self.gender_combo.setCurrentIndex(0)
            self.age_combo.setCurrentIndex(2)
            self.body_combo.setCurrentIndex(1)
            self.ethnicity_combo.setCurrentIndex(1)
            self.style_combo.setCurrentIndex(0)

    def load_preset(self, preset_key):
        preset = PRESETS.get(preset_key, CharacterPreset())
        self.current_preset = preset

        # Update UI - map enum values to combo indices
        self.name_input.setText(preset.name)

        # Gender
        gender_idx = {Gender.FEMALE: 0, Gender.MALE: 1, Gender.ANDROGYNOUS: 2}.get(preset.gender, 0)
        self.gender_combo.setCurrentIndex(gender_idx)

        # Age
        age_idx = {
            AgeGroup.CHILD: 0, AgeGroup.TEEN: 1, AgeGroup.YOUNG_ADULT: 2,
            AgeGroup.ADULT: 3, AgeGroup.MIDDLE_AGED: 4, AgeGroup.ELDERLY: 5
        }.get(preset.age, 2)
        self.age_combo.setCurrentIndex(age_idx)

        # Body type
        self.body_combo.setCurrentIndex(list(BodyType).index(preset.body_type))

        # Ethnicity
        eth_idx = {
            Ethnicity.CAUCASIAN: 0, Ethnicity.ASIAN: 1, Ethnicity.AFRICAN: 2,
            Ethnicity.LATINO: 3, Ethnicity.MIXED: 4
        }.get(preset.ethnicity, 1)
        self.ethnicity_combo.setCurrentIndex(eth_idx)

        # Style
        style_idx = {"realistic": 0, "stylized": 1, "anime": 2}.get(preset.style, 0)
        self.style_combo.setCurrentIndex(style_idx)

        self.update_info()

    def update_info(self):
        info = f"""Current Preset: {self.current_preset.name}
Gender: {self.current_preset.gender.value}
Age: {self.current_preset.age.value}
Body Type: {self.current_preset.body_type.value}
Ethnicity: {self.current_preset.ethnicity.value}
Style: {self.current_preset.style}
Muscle Definition: {self.current_preset.muscle_definition}
Skin Tone: {self.current_preset.skin_tone}"""
        self.info_text.setText(info)

    def get_preset_from_ui(self):
        preset = CharacterPreset()
        preset.name = self.name_input.text() or "Custom Character"

        # Map combo box indices to enum values (avoids text parsing issues)
        gender_map = {0: Gender.FEMALE, 1: Gender.MALE, 2: Gender.ANDROGYNOUS}
        age_map = {
            0: AgeGroup.CHILD, 1: AgeGroup.TEEN, 2: AgeGroup.YOUNG_ADULT,
            3: AgeGroup.ADULT, 4: AgeGroup.MIDDLE_AGED, 5: AgeGroup.ELDERLY
        }
        ethnicity_map = {
            0: Ethnicity.CAUCASIAN, 1: Ethnicity.ASIAN, 2: Ethnicity.AFRICAN,
            3: Ethnicity.LATINO, 4: Ethnicity.MIXED
        }
        style_map = {0: "realistic", 1: "stylized", 2: "anime"}

        preset.gender = gender_map.get(self.gender_combo.currentIndex(), Gender.FEMALE)
        preset.age = age_map.get(self.age_combo.currentIndex(), AgeGroup.YOUNG_ADULT)
        preset.body_type = list(BodyType)[self.body_combo.currentIndex()]
        preset.ethnicity = ethnicity_map.get(self.ethnicity_combo.currentIndex(), Ethnicity.ASIAN)
        preset.style = style_map.get(self.style_combo.currentIndex(), "realistic")

        # Get body measurements from sliders
        m = preset.measurements
        m.height = self.body_sliders["height"][0].value() / 100
        m.weight = self.body_sliders["weight"][0].value() / 100
        m.shoulder_width = self.body_sliders["shoulder_width"][0].value() / 100
        m.chest_width = self.body_sliders["chest_width"][0].value() / 100
        m.waist_width = self.body_sliders["waist_width"][0].value() / 100
        m.hip_width = self.body_sliders["hip_width"][0].value() / 100
        m.arm_length = self.body_sliders["arm_length"][0].value() / 100
        m.leg_length = self.body_sliders["leg_length"][0].value() / 100
        preset.muscle_definition = self.body_sliders["muscle"][0].value() / 100

        return preset

    def generate_character(self):
        self.current_preset = self.get_preset_from_ui()
        self.update_info()

        self.generate_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_bar.showMessage("Generating character mesh...")

        self.gen_thread = GenerationThread(self.current_preset)
        self.gen_thread.progress.connect(self.progress_bar.setValue)
        self.gen_thread.finished.connect(self.on_generation_finished)
        self.gen_thread.start()

    def on_generation_finished(self, result):
        self.generate_btn.setEnabled(True)
        self.progress_bar.setVisible(False)

        if isinstance(result, Exception):
            QMessageBox.critical(self, "Error", f"Generation failed: {str(result)}")
            self.status_bar.showMessage("Generation failed!")
            return

        self.current_mesh = result
        self.preview.set_mesh(result)

        # Enable export buttons
        self.export_obj_btn.setEnabled(True)
        self.export_blend_btn.setEnabled(True)
        self.export_fbx_btn.setEnabled(True)

        stats = result.get_stats()
        self.status_bar.showMessage(
            f"Generated: {stats['vertices']} vertices, {stats['faces']} faces | "
            f"Ready to export"
        )

    def browse_export_dir(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Export Directory", self.export_dir)
        if dir_path:
            self.export_dir = dir_path
            self.export_path_label.setText(f"Export to: {self.export_dir}")

    def export_obj(self):
        if not self.current_mesh:
            return

        filename = f"{self.current_preset.name.replace(' ', '_')}.obj"
        filepath = os.path.join(self.export_dir, filename)

        try:
            MeshExporter.export_obj(self.current_mesh, filepath)
            QMessageBox.information(self, "Success", f"OBJ exported to:\n{filepath}")
            self.status_bar.showMessage(f"Exported OBJ: {filepath}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed: {str(e)}")

    def export_blend(self):
        if not self.current_mesh:
            return

        filename = f"{self.current_preset.name.replace(' ', '_')}_blender.py"
        filepath = os.path.join(self.export_dir, filename)

        try:
            MeshExporter.export_blend_script(self.current_mesh, self.current_preset, filepath)
            QMessageBox.information(
                self, "Success", 
                f"Blender script exported to:\n{filepath}\n\n"
                "Open Blender > Scripting tab > Open this file > Run Script"
            )
            self.status_bar.showMessage(f"Exported Blender script: {filepath}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed: {str(e)}")

    def export_fbx(self):
        if not self.current_mesh:
            return

        filename = f"{self.current_preset.name.replace(' ', '_')}.fbx"
        filepath = os.path.join(self.export_dir, filename)

        try:
            MeshExporter.export_fbx_script(self.current_mesh, filepath)
            QMessageBox.information(
                self, "Success",
                f"FBX export script created.\n"
                "Run the Blender script first, then run the FBX export script in Blender."
            )
            self.status_bar.showMessage("FBX export script created")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed: {str(e)}")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Set application font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    window = CharacterGeneratorApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
