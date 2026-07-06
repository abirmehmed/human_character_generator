"""
Human Character Generator - Configuration & Data Models
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional
import json

class Gender(Enum):
    FEMALE = "female"
    MALE = "male"
    ANDROGYNOUS = "androgynous"

class AgeGroup(Enum):
    CHILD = "child"
    TEEN = "teen"
    YOUNG_ADULT = "young"
    ADULT = "adult"
    MIDDLE_AGED = "middle"
    ELDERLY = "elderly"

class BodyType(Enum):
    ECTOMORPH = "ectomorph"
    MESOMORPH = "mesomorph"
    ENDOMORPH = "endomorph"
    HOURGLASS = "hourglass"
    PEAR = "pear"
    INVERTED_TRIANGLE = "inverted_triangle"

class Ethnicity(Enum):
    CAUCASIAN = "caucasian"
    ASIAN = "asian"
    AFRICAN = "african"
    LATINO = "latino"
    MIXED = "mixed"

@dataclass
class BodyMeasurements:
    """Anthropometric measurements in meters"""
    height: float = 1.65
    weight: float = 58.0

    # Head
    head_height: float = 0.23
    head_width: float = 0.15
    head_depth: float = 0.19
    neck_length: float = 0.10
    neck_width: float = 0.08

    # Torso
    shoulder_width: float = 0.38
    chest_width: float = 0.32
    chest_depth: float = 0.22
    waist_width: float = 0.26
    waist_depth: float = 0.20
    hip_width: float = 0.36
    hip_depth: float = 0.24
    torso_length: float = 0.50

    # Arms
    arm_length: float = 0.70
    upper_arm_length: float = 0.30
    forearm_length: float = 0.25
    hand_length: float = 0.18

    # Legs
    leg_length: float = 0.85
    thigh_length: float = 0.42
    calf_length: float = 0.38
    foot_length: float = 0.24

    # Proportions
    leg_to_torso_ratio: float = 1.0
    shoulder_to_hip_ratio: float = 1.06
    waist_to_hip_ratio: float = 0.72

    def apply_gender(self, gender: Gender):
        if gender == Gender.MALE:
            self.shoulder_width *= 1.15
            self.chest_width *= 1.10
            self.hip_width *= 0.95
            self.waist_width *= 1.05
            self.arm_length *= 1.05
            self.leg_length *= 1.02
            self.head_width *= 1.08
            self.shoulder_to_hip_ratio = 1.25
            self.waist_to_hip_ratio = 0.85
        elif gender == Gender.FEMALE:
            self.shoulder_width *= 0.95
            self.chest_width *= 1.05
            self.hip_width *= 1.08
            self.waist_width *= 0.90
            self.arm_length *= 0.98
            self.shoulder_to_hip_ratio = 0.95
            self.waist_to_hip_ratio = 0.70

    def apply_age(self, age: AgeGroup):
        factors = {
            AgeGroup.CHILD: {'head_height': 1.3, 'head_width': 1.2, 'leg_to_torso_ratio': 0.85, 'height': 0.65},
            AgeGroup.TEEN: {'head_height': 1.1, 'height': 0.85, 'leg_to_torso_ratio': 1.05},
            AgeGroup.YOUNG_ADULT: {'height': 1.0, 'leg_to_torso_ratio': 1.02},
            AgeGroup.ADULT: {'height': 1.0, 'waist_width': 1.05},
            AgeGroup.MIDDLE_AGED: {'waist_width': 1.15, 'weight': 1.15, 'height': 0.98},
            AgeGroup.ELDERLY: {'height': 0.95, 'waist_width': 1.2, 'head_height': 1.05, 'weight': 1.1}
        }
        for attr, factor in factors.get(age, {}).items():
            setattr(self, attr, getattr(self, attr) * factor)

    def apply_body_type(self, body_type: BodyType):
        modifiers = {
            BodyType.ECTOMORPH: {'shoulder_width': 0.95, 'chest_width': 0.92, 'hip_width': 0.92, 'weight': 0.85},
            BodyType.MESOMORPH: {'shoulder_width': 1.1, 'chest_width': 1.12, 'weight': 1.15},
            BodyType.ENDOMORPH: {'waist_width': 1.2, 'hip_width': 1.15, 'weight': 1.25},
            BodyType.HOURGLASS: {'shoulder_width': 1.05, 'waist_width': 0.85, 'hip_width': 1.1, 'chest_width': 1.08},
            BodyType.PEAR: {'shoulder_width': 0.95, 'hip_width': 1.15},
            BodyType.INVERTED_TRIANGLE: {'shoulder_width': 1.15, 'hip_width': 0.92, 'chest_width': 1.12}
        }
        for attr, factor in modifiers.get(body_type, {}).items():
            setattr(self, attr, getattr(self, attr) * factor)

@dataclass
class FaceFeatures:
    """Facial feature parameters"""
    # Face shape
    face_width: float = 1.0
    face_length: float = 1.0
    jaw_width: float = 1.0
    chin_pointedness: float = 0.5

    # Eyes
    eye_size: float = 1.0
    eye_spacing: float = 1.0
    eye_tilt: float = 0.0  # -1 = downturned, 1 = upturned
    eye_depth: float = 1.0

    # Nose
    nose_length: float = 1.0
    nose_width: float = 1.0
    nose_bridge_height: float = 1.0
    nose_tip_size: float = 1.0

    # Mouth
    mouth_width: float = 1.0
    lip_fullness: float = 1.0
    lip_curve: float = 0.0

    # Brow
    brow_ridge: float = 1.0
    brow_arch: float = 0.5

    # Cheeks
    cheekbone_prominence: float = 1.0
    cheek_fullness: float = 1.0

@dataclass
class CharacterPreset:
    """Complete character preset"""
    name: str = "Default"
    gender: Gender = Gender.FEMALE
    age: AgeGroup = AgeGroup.YOUNG_ADULT
    body_type: BodyType = BodyType.MESOMORPH
    ethnicity: Ethnicity = Ethnicity.ASIAN
    measurements: BodyMeasurements = field(default_factory=BodyMeasurements)
    face: FaceFeatures = field(default_factory=FaceFeatures)

    # Style presets
    style: str = "realistic"  # realistic, stylized, anime
    muscle_definition: float = 0.5
    skin_tone: float = 0.5  # 0 = pale, 1 = dark

    def build_measurements(self):
        self.measurements = BodyMeasurements()
        self.measurements.apply_gender(self.gender)
        self.measurements.apply_age(self.age)
        self.measurements.apply_body_type(self.body_type)
        return self.measurements

# Preset characters
PRESETS = {
    "momiji": CharacterPreset(
        name="Momiji (DOA Style)",
        gender=Gender.FEMALE,
        age=AgeGroup.YOUNG_ADULT,
        body_type=BodyType.MESOMORPH,
        ethnicity=Ethnicity.ASIAN,
        style="realistic",
        muscle_definition=0.7,
        skin_tone=0.3
    ),
    "tifa": CharacterPreset(
        name="Tifa (FF7 Style)",
        gender=Gender.FEMALE,
        age=AgeGroup.YOUNG_ADULT,
        body_type=BodyType.MESOMORPH,
        ethnicity=Ethnicity.ASIAN,
        style="realistic",
        muscle_definition=0.8,
        skin_tone=0.35
    ),
    "generic_female": CharacterPreset(
        name="Generic Female",
        gender=Gender.FEMALE,
        age=AgeGroup.YOUNG_ADULT,
        body_type=BodyType.HOURGLASS
    ),
    "generic_male": CharacterPreset(
        name="Generic Male",
        gender=Gender.MALE,
        age=AgeGroup.ADULT,
        body_type=BodyType.MESOMORPH
    )
}
