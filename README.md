# Spatial3DInterpolation

Spatial3DInterpolation package featuring a core three-dimensional Inverse Distance Weighting (IDW) interpolation algorithm. Includes advanced 3D features like anisotropic power components, parameter optimization, and an ellipsoid search neighborhood for local interpolation.

## Features

- **3D Inverse Distance Weighting (IDW)**: Core interpolation algorithm for 3D spatial data
- **Anisotropic Power Components**: Support for direction-dependent weighting
- **Parameter Optimization**: Automated tuning of interpolation parameters
- **Ellipsoid Search Neighborhood**: Advanced local interpolation with ellipsoidal search regions
- **Easy to Use**: Simple API for fitting and predicting

## Installation

### Requirements

- Python 3.9 or higher (developed and tested with Python 3.9.9)
- NumPy 1.21.5 or higher (tested with 1.21.5)
- SciPy 1.7.0 or higher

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

## Quick Start

```python
import spatial3dinterpolation as s3d
import numpy as np

# Your code here - example structure:
# Create sample 3D points and values
# points = np.array([[x1, y1, z1], [x2, y2, z2], ...])
# values = np.array([v1, v2, ...])

# Initialize and fit interpolator
# interpolator = s3d.IDW3D(power=2.0)
# interpolator.fit(points, values)

# Predict at new locations
# query_points = np.array([[x, y, z], ...])
# predictions = interpolator.predict(query_points)
```

## Project Structure

```
Spatial3DInterpolation/
├── src/spatial3dinterpolation/  # Main package source code
│   ├── __init__.py              # Package initialization
│   ├── interpolation.py         # Core IDW3D interpolation algorithms
│   ├── optimization.py          # Parameter optimization functions
│   └── utils.py                 # Utility functions (ellipsoid search, etc.)
├── examples/                    # Example notebooks and scripts
├── tests/                       # Unit tests
├── pyproject.toml              # Package configuration and metadata
├── requirements.txt            # Core dependencies
└── README.md                   # This file
```

## Migrating Your Code

If you have existing Python files (`.py`) and notebooks (`.ipynb`):

1. **Place your main implementation** in the appropriate module:
   - Core interpolation logic → `src/spatial3dinterpolation/interpolation.py`
   - Optimization functions → `src/spatial3dinterpolation/optimization.py`
   - Helper functions → `src/spatial3dinterpolation/utils.py`

2. **Update the package `__init__.py`** to export your main classes/functions:
   ```python
   from .interpolation import IDW3D
   from .optimization import optimize_parameters
   ```

3. **Place your notebook** in the `examples/` directory

4. **Update imports** in your notebook:
   ```python
   import spatial3dinterpolation as s3d
   # or
   from spatial3dinterpolation import IDW3D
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

SENSE-UGent

## Acknowledgments

- Implements 3D Inverse Distance Weighting interpolation with advanced features
- Designed for spatial analysis and geoscience applications
