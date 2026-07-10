# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial Python package structure
- Package configuration with pyproject.toml
- Module structure for interpolation, optimization, and utilities
- Basic test infrastructure with pytest
- Comprehensive documentation (README, MIGRATION_GUIDE, QUICK_START, CONTRIBUTING)
- Example notebook template
- Requirements management (requirements.txt, requirements-dev.txt)
- Version compatibility: Python 3.9+ and NumPy 1.21.5+ (tested with Python 3.9.9 and NumPy 1.21.5)

### Changed
- Updated Python requirement to >=3.9 (original code developed with Python 3.9.9)
- Set NumPy requirement to >=1.21.5, <2.0 (original code tested with NumPy 1.21.5)

### Deprecated
- N/A

### Removed
- N/A

### Fixed
- N/A

### Security
- N/A

## [0.1.0] - 2025-12-10

### Added
- Initial package structure
- Basic package scaffolding

---

## How to Update This Changelog

### Version Format
- Use semantic versioning: MAJOR.MINOR.PATCH
- MAJOR: Incompatible API changes
- MINOR: New functionality (backwards compatible)
- PATCH: Bug fixes (backwards compatible)

### Categories
- **Added**: New features
- **Changed**: Changes in existing functionality
- **Deprecated**: Soon-to-be removed features
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Security vulnerability fixes

# Changelog

## [0.1.1] - 2025-12-11

### Added
- **Core 3D Interpolation:** Implemented the primary Inverse Distance Weighting (IDW) algorithm (`interpolate_idw_3d`) with anisotropic power components.
- **Package Structure:** Established a modern, production-ready Python package structure using `pyproject.toml` (PEP 621) and the `src/` directory layout.
- **Modularity:** Introduced specialized modules for clean separation of concerns:
    - `interpolation.py`: Core algorithm logic.
    - `optimization.py`: Placeholder for parameter assessment/optimization.
    - `utils.py`: Helper functions for geometric calculations (e.g., `is_within_ellipsoid`, `filter_data_by_xy_density`).
- **Dependencies:** Configured core scientific dependencies (`numpy`, `scipy`) and development tools (`pytest`, `black`, `mypy`) for Python 3.12 compatibility.
- **Documentation & Citation:** Added comprehensive `README.md`, `CITATION.cff`, and finalized docstrings referencing the published methodology.

### Fixed
- **Module Imports:** Resolved `NameError` issues by adding explicit `import numpy as np` statements to all relevant sub-modules (`utils.py`).

### Changed
- **Development Environment:** Moved the project environment target to Python 3.12.
- **Configuration:** Updated `pyproject.toml` constraints for better modern dependency management (NumPy >= 1.26.0, SciPy >= 1.12.0).

---

## [0.2.0] - 2026-07-08

### Added
- **Modularity:** 
    - `clhs.py`: updated clhs package implementation
    - `validation.py`: validation function added within sensitivity analysis framework
    - `utils.py`: updated with additional funcitons for plotting and processing
- **Examples** 
    - `clhss.ipynb`: notebook of clhss usage
    - `data_preprocessing.ipynb`: notebook of data preprocessing
    - `distribution_comparison.ipynb`: notebook of distribution comparison
    - `validation_visualisation.ipynb`: notebook of validation and visualisation
    

---