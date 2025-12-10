# Migration Guide

This guide helps you migrate your existing Python files and notebooks into the package structure.

## Important: Version Compatibility

Your code was developed and tested with:
- **Python 3.9.9**
- **NumPy 1.21.5**

The package configuration has been set to require:
- Python >= 3.9
- NumPy >= 1.21.5, < 2.0

This ensures compatibility with your existing code while allowing minor updates.

## Step 1: Organize Your Code

You mentioned you have:
- A `.py` file with the core implementation
- A notebook (`.ipynb`) as an example application

### Where to Place Your Files

1. **Core Implementation (.py file)**
   
   Your main Python implementation should be split into the appropriate modules:
   
   - **Interpolation logic** → `src/spatial3dinterpolation/interpolation.py`
     - Main IDW3D class
     - Interpolation algorithms
   
   - **Optimization functions** → `src/spatial3dinterpolation/optimization.py`
     - Parameter tuning
     - Cross-validation
   
   - **Utility functions** → `src/spatial3dinterpolation/utils.py`
     - Ellipsoid search
     - Distance calculations
     - Helper functions

2. **Example Notebook (.ipynb file)**
   
   - Place in `examples/` directory
   - Rename to something descriptive (e.g., `examples/basic_usage.ipynb`)

## Step 2: Update Your Code Structure

### Example: Splitting Your .py File

If your original file looks like this:

```python
# my_interpolation.py

import numpy as np

class IDW3D:
    def __init__(self, power=2.0):
        self.power = power
    
    def fit(self, points, values):
        # implementation
        pass
    
    def predict(self, query_points):
        # implementation
        pass

def optimize_parameters(points, values):
    # optimization code
    pass

def ellipsoid_search(center, points, radii):
    # search code
    pass
```

**Split it into:**

1. `src/spatial3dinterpolation/interpolation.py`:
```python
import numpy as np

class IDW3D:
    def __init__(self, power=2.0):
        self.power = power
    
    def fit(self, points, values):
        # implementation
        pass
    
    def predict(self, query_points):
        # implementation
        pass
```

2. `src/spatial3dinterpolation/optimization.py`:
```python
def optimize_parameters(points, values):
    # optimization code
    pass
```

3. `src/spatial3dinterpolation/utils.py`:
```python
def ellipsoid_search(center, points, radii):
    # search code
    pass
```

## Step 3: Update Package Exports

Edit `src/spatial3dinterpolation/__init__.py` to export your classes/functions:

```python
"""
Spatial3DInterpolation - 3D Inverse Distance Weighting (IDW) Interpolation Package
"""

__version__ = "0.1.0"
__author__ = "SENSE-UGent"

# Import main components
from .interpolation import IDW3D
from .optimization import optimize_parameters
from .utils import ellipsoid_search

__all__ = [
    "__version__",
    "__author__",
    "IDW3D",
    "optimize_parameters",
    "ellipsoid_search",
]
```

## Step 4: Update Your Notebook

In your notebook, replace any local imports with package imports:

**Before:**
```python
# If you had:
from my_interpolation import IDW3D, optimize_parameters
```

**After:**
```python
import spatial3dinterpolation as s3d

# Use like:
interpolator = s3d.IDW3D(power=2.0)
# or
from spatial3dinterpolation import IDW3D
interpolator = IDW3D(power=2.0)
```

## Step 5: Install the Package

```bash
# Install in editable/development mode
pip install -e .

# Or with example dependencies for notebooks
pip install -e ".[examples]"
```

## Step 6: Test Your Installation

Create a simple test script:

```python
# test_import.py
import spatial3dinterpolation as s3d

print(f"Package version: {s3d.__version__}")
print(f"Available components: {s3d.__all__}")

# Try importing your classes
from spatial3dinterpolation import IDW3D
print("Import successful!")
```

Run it:
```bash
python test_import.py
```

## Step 7: Add Tests

Add unit tests in `tests/test_interpolation.py`:

```python
import pytest
import numpy as np
from spatial3dinterpolation import IDW3D

def test_idw3d_initialization():
    """Test IDW3D interpolator initialization."""
    interpolator = IDW3D(power=2.0)
    assert interpolator.power == 2.0

def test_idw3d_basic_interpolation():
    """Test basic interpolation."""
    points = np.array([[0, 0, 0], [1, 1, 1], [2, 2, 2]])
    values = np.array([0, 1, 2])
    
    interpolator = IDW3D()
    interpolator.fit(points, values)
    
    query_points = np.array([[0.5, 0.5, 0.5]])
    predictions = interpolator.predict(query_points)
    
    assert predictions.shape == (1,)
```

Run tests:
```bash
pytest
```

## Step 8: Document Your Functions

Add docstrings following NumPy style:

```python
def optimize_parameters(points, values, cv_folds=5):
    """
    Optimize interpolation parameters using cross-validation.
    
    Parameters
    ----------
    points : ndarray, shape (n_samples, 3)
        Known data point coordinates (x, y, z).
    values : ndarray, shape (n_samples,)
        Values at known points.
    cv_folds : int, default=5
        Number of cross-validation folds.
    
    Returns
    -------
    params : dict
        Dictionary containing optimized parameters.
    
    Examples
    --------
    >>> points = np.array([[0, 0, 0], [1, 1, 1]])
    >>> values = np.array([1.0, 2.0])
    >>> params = optimize_parameters(points, values)
    """
    pass
```

## Common Issues

### Import Errors

If you get `ModuleNotFoundError: No module named 'spatial3dinterpolation'`:
- Make sure you installed the package: `pip install -e .`
- Check you're in the right directory
- Restart your Jupyter kernel if using notebooks

### Relative Imports

Inside the package, use relative imports:
```python
# In src/spatial3dinterpolation/interpolation.py
from .utils import ellipsoid_search  # Good
# from utils import ellipsoid_search  # Bad
```

### Dependencies

If you use additional libraries, add them to `pyproject.toml`:
```toml
dependencies = [
    "numpy>=1.20.0",
    "scipy>=1.7.0",
    "your_new_dependency>=1.0.0",
]
```

## Next Steps

1. **Version Control**: Commit your changes
   ```bash
   git add .
   git commit -m "Migrate to package structure"
   git push
   ```

2. **Documentation**: Consider adding more detailed docs in a `docs/` folder

3. **CI/CD**: Set up GitHub Actions for automated testing

4. **Publishing**: When ready, publish to PyPI:
   ```bash
   python -m build
   python -m twine upload dist/*
   ```

## Need Help?

If you encounter issues:
1. Check the main README.md
2. Look at the example structure in the package
3. Open an issue on GitHub
