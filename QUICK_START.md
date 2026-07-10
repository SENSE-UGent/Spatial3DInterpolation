# Quick Start Guide

Welcome to the Spatial3DInterpolation package! This guide will help you get started with the package structure.

## Version Information

This package is configured for:
- **Python >=3.12** (initially developed/tested with Python 3.9.9)
- **NumPy >=1.26.0,<3.0** (developed/tested with NumPy 1.21.5)
- **SciPy >=1.12.0**

## What Was Created

A complete Python package structure following modern best practices:

### 1. **Package Configuration** (`pyproject.toml`)
   - Modern Python packaging standard
   - Defines package metadata and dependencies
   - Configures testing and code quality tools

### 2. **Source Code** (`src/spatial3dinterpolation/`)
   - **`__init__.py`**: Package entry point, defines what gets imported
   - **`interpolation.py`**: For your 3D IDW interpolation algorithms
   - **`optimization.py`**: For parameter optimization functions
   - **`utils.py`**: For helper functions (ellipsoid search, etc.)

### 3. **Examples** (`examples/`)
   - Place your Jupyter notebooks here
   - Includes a README with instructions

### 4. **Tests** (`tests/`)
   - Unit tests for your code
   - Already configured with pytest
   - Includes a basic test that passes

### 5. **Documentation**
   - Updated `README.md` with full documentation
   - `MIGRATION_GUIDE.md` with step-by-step migration instructions
   - This `QUICK_START.md` guide

## Installation Verification

The package has been tested and verified to:
- ✅ Install successfully with `pip install -e .`
- ✅ Import correctly: `import spatial3dinterpolation`
- ✅ Pass basic tests with `pytest`

## How to Add Your Code

### Step 1: Add Your Implementation

Take your existing `.py` file and split it into the appropriate modules:

**Example: If your file `idw_interpolation.py` contains:**
```python
import numpy as np
from scipy.spatial import cKDTree

class IDW3D:
    def __init__(self, power=2.0):
        self.power = power
        self.tree = None
        
    def fit(self, points, values):
        """Fit the interpolator."""
        self.points = points
        self.values = values
        self.tree = cKDTree(points)
        
    def predict(self, query_points):
        """Predict values at query points."""
        # Your implementation
        pass

def optimize_idw_power(points, values):
    """Optimize the power parameter."""
    # Your implementation
    pass

def ellipsoid_search(center, points, radii):
    """Search within an ellipsoid."""
    # Your implementation
    pass
```

**Split it into:**

1. Copy the `IDW3D` class → `src/spatial3dinterpolation/interpolation.py`
2. Copy `optimize_idw_power` → `src/spatial3dinterpolation/optimization.py`
3. Copy `ellipsoid_search` → `src/spatial3dinterpolation/utils.py`

### Step 2: Update Package Exports

Edit `src/spatial3dinterpolation/__init__.py`:

```python
"""
Spatial3DInterpolation - 3D Inverse Distance Weighting (IDW) Interpolation Package
"""

__version__ = "0.2.0"
__author__ = "Pablo De Weerdt (SENSE-UGent)"

# Import your main components
from .interpolation import IDW3D
from .optimization import optimize_idw_power
from .utils import ellipsoid_search

__all__ = [
    "__version__",
    "__author__",
    "IDW3D",
    "optimize_idw_power",
    "ellipsoid_search",
]
```

### Step 3: Add Your Notebook

1. Copy your `.ipynb` file to `examples/`
2. Update the imports in your notebook:

**Before:**
```python
from idw_interpolation import IDW3D
```

**After:**
```python
import spatial3dinterpolation as s3d

# Use it:
interpolator = s3d.IDW3D(power=2.0)

# Or import directly:
from spatial3dinterpolation import IDW3D
interpolator = IDW3D(power=2.0)
```

### Step 4: Test Your Package

```bash
# Reinstall to pick up changes
pip install -e .

# Test import
python -c "from spatial3dinterpolation import IDW3D; print('Success!')"

# Run tests
pytest
```

## Common Commands

```bash
# Install the package in development mode
pip install -e .

# Install with development dependencies
pip install -e ".[dev]"

# Install with example dependencies (for notebooks)
pip install -e ".[examples]"

# Run all tests
pytest

# Run specific test file
pytest tests/test_interpolation.py

# Run with verbose output
pytest -v

# Format code with black (after installing dev dependencies)
black src/ tests/

# Type check with mypy (after installing dev dependencies)
mypy src/
```

## Directory Structure Explained

```
Spatial3DInterpolation/
│
├── src/                        # Source code directory
│   └── spatial3dinterpolation/ # Main package
│       ├── __init__.py         # Package initialization & exports
│       ├── interpolation.py    # Core IDW3D algorithms
│       ├── optimization.py     # Parameter optimization
│       └── utils.py            # Helper functions
│
├── examples/                   # Example notebooks and scripts
│   └── README.md               # Instructions for examples
│
├── tests/                      # Unit tests
│   ├── conftest.py            # Test configuration
│   └── test_interpolation.py # Test cases
│
├── pyproject.toml             # Package configuration (main config file)
├── requirements.txt           # Core dependencies
├── requirements-dev.txt       # Development dependencies
├── MANIFEST.in                # Files to include in distribution
├── MIGRATION_GUIDE.md         # Detailed migration instructions
├── QUICK_START.md             # This file
├── README.md                  # Main documentation
├── LICENSE                    # MIT License
└── .gitignore                # Git ignore patterns
```

## Key Features of This Structure

1. **Modern Standard**: Uses `pyproject.toml` (PEP 621)
2. **Src Layout**: Prevents import errors during development
3. **Editable Install**: Changes reflected immediately with `pip install -e .`
4. **Modular**: Organized into logical modules
5. **Testable**: Includes test framework with pytest
6. **Documented**: Comprehensive README and guides
7. **Dependencies**: Clearly defined in pyproject.toml

## What's Already Working

- ✅ Package installs without errors
- ✅ Basic imports work
- ✅ Test framework is set up
- ✅ Dependencies are properly defined
- ✅ Git ignores build artifacts

## Next Steps

1. **Add your implementation** to the module files
2. **Update `__init__.py`** to export your classes
3. **Add your notebook** to `examples/`
4. **Write tests** for your functions
5. **Update README** if needed with specific usage examples

## Getting Help

- See `MIGRATION_GUIDE.md` for detailed step-by-step instructions
- See `README.md` for full documentation
- Check `examples/README.md` for notebook guidance

## Package Publishing (Future)

When ready to publish to PyPI:

```bash
# Install build tools
pip install build twine

# Build the package
python -m build

# Upload to PyPI (test first!)
python -m twine upload --repository-url https://test.pypi.org/legacy/ dist/*

# If test.pypi.org works, upload to real PyPI
python -m twine upload dist/*
```

## Questions?

This structure follows Python packaging best practices as of 2025:
- PEP 517/518: Build system requirements
- PEP 621: Project metadata
- PEP 660: Editable installs

The structure is designed to be:
- Easy to maintain
- Easy to test
- Easy to distribute
- Compatible with all Python packaging tools
