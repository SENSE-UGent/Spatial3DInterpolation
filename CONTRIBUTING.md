# Contributing to Spatial3DInterpolation

Thank you for your interest in contributing to Spatial3DInterpolation! This document provides guidelines for contributing to the project.

## Getting Started

### Prerequisites

- Python 3.9 or higher (developed and tested with Python 3.9.9 and tested with 3.12)
- NumPy 1.21.5 or higher (tested with NumPy 1.21.5)
- Git
- pip

### Setting Up Development Environment

1. **Fork and clone the repository:**
   ```bash
   git clone https://github.com/SENSE-UGent/Spatial3DInterpolation.git
   cd Spatial3DInterpolation
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install the package in editable mode with development dependencies:**
   ```bash
   pip install -e ".[dev]"
   ```

## Package Structure

```
Spatial3DInterpolation/
├── src/spatial3dinterpolation/  # Main package code
│   ├── __init__.py              # Package initialization
│   ├── interpolation.py         # Core interpolation algorithms
│   ├── optimization.py          # Parameter optimization
│   └── utils.py                 # Utility functions
├── tests/                       # Test suite
│   ├── conftest.py             # Test configuration
│   └── test_*.py               # Test files
├── examples/                    # Example notebooks
├── docs/                        # Documentation (if added)
├── pyproject.toml              # Package configuration
└── README.md                   # Main documentation
```

## Development Workflow

### 1. Create a Branch

Create a branch for your feature or bug fix:

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/bug-description
```

### 2. Make Changes

- Write clean, readable code
- Follow the existing code style
- Add docstrings to all functions and classes
- Keep functions focused and modular

### 3. Add Tests

All new code should have corresponding tests:

```python
# tests/test_your_feature.py
import pytest
import numpy as np
from spatial3dinterpolation import YourClass

def test_your_feature():
    """Test your new feature."""
    # Arrange
    input_data = np.array([1, 2, 3])
    
    # Act
    result = YourClass().process(input_data)
    
    # Assert
    assert result is not None
    assert len(result) == 3
```

### 4. Run Tests

Before committing, make sure all tests pass:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=spatial3dinterpolation

# Run specific test file
pytest tests/test_interpolation.py

# Run with verbose output
pytest -v
```

### 5. Format Your Code

Use `black` for code formatting:

```bash
black src/ tests/
```

### 6. Type Checking (Optional)

If you've added type hints:

```bash
mypy src/
```

### 7. Commit Your Changes

Write clear, descriptive commit messages:

```bash
git add .
git commit -m "Add feature: description of what you added"
```

Good commit message examples:
- `Add anisotropic IDW interpolation support`
- `Fix bug in ellipsoid search boundary conditions`
- `Improve optimization performance by 30%`
- `Add tests for edge cases in distance calculation`

### 8. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a Pull Request on GitHub with:
- Clear description of changes
- Reference to any related issues
- Screenshots/examples if applicable

## Code Style Guidelines

### Python Style

- Follow [PEP 8](https://pep8.org/) style guide
- Use 4 spaces for indentation
- Maximum line length: 88 characters (Black default)
- Use meaningful variable names

### Docstring Format

Use NumPy-style docstrings:

```python
def interpolate_3d(points, values, query_points, power=2.0):
    """
    Perform 3D inverse distance weighting interpolation.
    
    Parameters
    ----------
    points : ndarray, shape (n_samples, 3)
        Known data point coordinates (x, y, z).
    values : ndarray, shape (n_samples,)
        Values at known points.
    query_points : ndarray, shape (n_queries, 3)
        Points at which to interpolate.
    power : float, default=2.0
        Power parameter for IDW.
    
    Returns
    -------
    predictions : ndarray, shape (n_queries,)
        Interpolated values at query points.
    
    Examples
    --------
    >>> points = np.array([[0, 0, 0], [1, 1, 1]])
    >>> values = np.array([1.0, 2.0])
    >>> query = np.array([[0.5, 0.5, 0.5]])
    >>> result = interpolate_3d(points, values, query)
    >>> print(result)
    [1.5]
    
    Notes
    -----
    This implements the standard IDW formula with distance-based weighting.
    """
    pass
```

### Import Organization

Organize imports in this order:

```python
# Standard library imports
import os
import sys

# Third-party imports
import numpy as np
import scipy
from scipy.spatial import cKDTree

# Local imports
from .utils import ellipsoid_search
from .optimization import optimize_parameters
```

## Testing Guidelines

### Test Structure

- One test file per module: `test_<module_name>.py`
- Test function names should be descriptive: `test_<what_is_being_tested>`
- Use fixtures for common test data (see `tests/conftest.py`)

### Test Coverage

Aim for high test coverage:
- All public functions should have tests
- Test edge cases and error conditions
- Test with various input types and sizes

Example:

```python
def test_idw3d_with_various_powers():
    """Test IDW3D with different power parameters."""
    points = np.array([[0, 0, 0], [1, 1, 1], [2, 2, 2]])
    values = np.array([0, 1, 2])
    query = np.array([[0.5, 0.5, 0.5]])
    
    for power in [1.0, 2.0, 3.0]:
        interpolator = IDW3D(power=power)
        interpolator.fit(points, values)
        result = interpolator.predict(query)
        assert 0 <= result[0] <= 2, f"Failed for power={power}"
```

### Running Tests Locally

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=spatial3dinterpolation --cov-report=html

# Run specific test
pytest tests/test_interpolation.py::test_idw3d_initialization

# Run tests matching a pattern
pytest -k "optimization"

# Run with verbose output
pytest -v

# Stop at first failure
pytest -x
```

## Documentation

### Code Documentation

- All public functions/classes must have docstrings
- Use NumPy-style docstrings
- Include examples in docstrings when helpful
- Document parameters, return values, and exceptions

### README Updates

If your changes affect usage:
- Update the README.md
- Add examples if introducing new features
- Update installation instructions if needed

### Example Notebooks

For significant new features:
- Add or update example notebooks in `examples/`
- Include clear explanations and visualizations
- Test that notebooks run without errors

## Pull Request Process

1. **Update documentation**: Ensure README and docstrings are current
2. **Add tests**: All new code should have tests
3. **Run the test suite**: Make sure all tests pass
4. **Format code**: Run `black` on your changes
5. **Write clear PR description**: Explain what and why
6. **Link related issues**: Use "Fixes #123" or "Relates to #456"
7. **Be responsive**: Address review comments promptly

## Reporting Bugs

When reporting bugs, please include:

- **Description**: Clear description of the bug
- **Steps to reproduce**: Minimal code example
- **Expected behavior**: What should happen
- **Actual behavior**: What actually happens
- **Environment**: Python version, OS, package version
- **Error messages**: Full traceback if applicable

Example bug report:

```markdown
**Description**: IDW3D fails with negative coordinates

**To Reproduce**:
```python
from spatial3dinterpolation import IDW3D
import numpy as np

points = np.array([[-1, -1, -1], [1, 1, 1]])
values = np.array([0, 1])
interpolator = IDW3D()
interpolator.fit(points, values)  # Raises ValueError
```

**Expected**: Should handle negative coordinates
**Actual**: Raises ValueError: "Coordinates must be positive"
**Environment**: Python 3.10, Ubuntu 22.04, spatial3dinterpolation 0.1.0
```

## Suggesting Features

Feature suggestions are welcome! Please include:

- **Use case**: Why is this feature needed?
- **Proposed solution**: How should it work?
- **Alternatives**: Other approaches you considered
- **Examples**: Code examples of how it would be used

## Code Review Process

All contributions go through code review:

1. **Automated checks**: Tests and linting must pass
2. **Maintainer review**: At least one maintainer approval required
3. **Discussion**: Be open to feedback and suggestions
4. **Iteration**: Make requested changes promptly

## Release Process

(For maintainers)

1. Update version in `pyproject.toml`
2. Update `CHANGELOG.md`
3. Create a git tag: `git tag v0.1.1`
4. Push tag: `git push --tags`
5. Build and publish to PyPI:
   ```bash
   python -m build
   python -m twine upload dist/*
   ```

## Questions?

- Open an issue for bugs or feature requests
- Start a discussion for questions or ideas
- Check existing issues before creating new ones

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Thank You!

Your contributions help make Spatial3DInterpolation better for everyone!
