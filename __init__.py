"""
Human Character Generator
A Python package for generating realistic 3D human characters.

Usage:
    from human_character_generator import CharacterPreset, HumanMeshBuilder

    preset = CharacterPreset(name="MyChar", gender=Gender.FEMALE)
    builder = HumanMeshBuilder(preset)
    mesh = builder.build()
"""

__version__ = "1.0.0"
__author__ = "AI Assistant"

from config import (
    Gender, AgeGroup, BodyType, Ethnicity,
    CharacterPreset, BodyMeasurements, FaceFeatures, PRESETS
)
from mesh_generator import (
    Vertex, Mesh, HumanMeshBuilder, MeshExporter
)

__all__ = [
    'Gender', 'AgeGroup', 'BodyType', 'Ethnicity',
    'CharacterPreset', 'BodyMeasurements', 'FaceFeatures', 'PRESETS',
    'Vertex', 'Mesh', 'HumanMeshBuilder', 'MeshExporter'
]
