from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="human-character-generator",
    version="1.0.0",
    author="AI Assistant",
    description="Generate realistic 3D human characters with parametric controls",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Graphics :: 3D Modeling",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=[
        "PyQt6>=6.4.0",
        "numpy>=1.24.0",
    ],
    extras_require={
        "dev": ["pytest>=7.3.0", "black>=23.3.0"],
        "advanced": ["trimesh>=3.20.0", "Pillow>=9.5.0"],
    },
    entry_points={
        "console_scripts": [
            "hchar-gen=cli:main",
            "hchar-gui=main_gui:main",
        ],
    },
)
