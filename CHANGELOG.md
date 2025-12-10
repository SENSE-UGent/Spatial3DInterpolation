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

### Example Entry

```markdown
## [1.2.0] - 2025-12-15

### Added
- Anisotropic IDW interpolation support
- Ellipsoid search with rotation matrices
- Cross-validation for parameter optimization

### Changed
- Improved performance of distance calculations by 30%
- Updated API for IDW3D class initialization

### Fixed
- Fixed bug in boundary conditions for ellipsoid search
- Corrected handling of duplicate points

### Security
- Updated numpy dependency to address CVE-XXXX-XXXX
```
