# Spatial3DInterpolation

Spatial3DInterpolation package featuring a core three-dimensional Inverse Distance Weighting (IDW) interpolation algorithm. Includes advanced 3D features like anisotropic power components, parameter optimization, and an ellipsoid search neighborhood for local interpolation.

## Features

- **3D Inverse Distance Weighting (IDW)**: Core interpolation algorithm for 3D spatial data
- **Anisotropic Power Components**: Support for direction-dependent weighting
- **Parameter Optimization**: Automated tuning of interpolation parameters
- **Ellipsoid Search Neighborhood**: Advanced local interpolation with ellipsoidal search regions
- **Easy to Use**: Simple API for fitting and predicting

## 📝 Citation

If you use this package in your research, please cite the following paper:

**Full Reference:**
De Weerdt, P., Verhegge, J., De Smedt, P., Van Haren, T., De Koninck, R., & Van De Vijver, E. (2025). *Three-Dimensional Spatial Reconstruction of Buried Peat Based on Legacy Borehole Data*. Mathematical Geosciences. \
**DOI:** [10.1007/s11004-025-10216-2](https://doi.org/10.1007/s11004-025-10216-2)

**BibTeX:**
```bibtex
@article{DeWeerdt2025Spatial3D,
  title={Three-Dimensional Spatial Reconstruction of Buried Peat Based on Legacy Borehole Data},
  author={De Weerdt, P. and Verhegge, J. and De Smedt, P. and Van Haren, T. and De Koninck, R. and Van De Vijver, E.},
  journal={Mathematical Geosciences},
  year={2025},
  doi={10.1007/s11004-025-10216-2}
}
```
## Installation

### Requirements

- Python 3.12 or higher (developed and tested with Python 3.12)
- NumPy >=1.26.0,<3.0
- SciPy >=1.12.0

### From Source

Clone the repository and install in development mode:

```bash
git clone https://github.com/SENSE-UGent/Spatial3DInterpolation.git
cd Spatial3DInterpolation
pip install -e .
```

### With Development Dependencies

To install with development tools (testing, linting, etc.):

```bash
pip install -e ".[dev]"
```

### With Example Dependencies

To run the example notebooks:

```bash
pip install -e ".[examples]"
```

## Project Structure

```
Spatial3DInterpolation/
├── src/spatial3dinterpolation/  # Main Python package source code
│   ├── __init__.py              # Package initialization (exports public functions)
│   ├── interpolation.py         # Core IDW3D interpolation algorithms
│   ├── optimization.py          # Parameter optimization functions (anisotropy)
│   └── utils.py                 # Utility functions (ellipsoid search, distance, filtering)
├── examples/                    # Example Jupyter notebooks and usage scripts
├── tests/                       # Unit tests for core functions (run via pytest)
├── **.github/**                   # (Future) GitHub Actions workflows for CI/CD
├── **.gitignore**                 # Files ignored by Git (e.g., virtual environments)
├── **CITATION.cff**               # GitHub's standard citation file for paper reference
├── **CHANGELOG.md**               # Version history and summary of changes (v0.1.1+)
├── **CONTRIBUTING.md**            # Guidelines for submitting contributions
├── **LICENSE**                    # Licensing information for the code (e.g., MIT)
├── **pyproject.toml**             # Modern package configuration (PEP 621) and tool settings (Black, MyPy)
├── **requirements.txt**           # Core runtime dependencies (NumPy, SciPy)
├── **requirements-dev.txt**       # Development dependencies (pytest, black, flake8)
└── **README.md**                  # This file (project entry point)
```

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black src/ tests/
```

### Type Checking

```bash
mypy src/
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Authors

Pablo De Weerdt (SENSE-UGent)

## Acknowledgments

- Implements 3D Inverse Distance Weighting interpolation with advanced features
- Designed for spatial analysis and geoscience applications
