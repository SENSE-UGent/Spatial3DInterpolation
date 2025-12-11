"""
Spatial3DInterpolation - 3D Inverse Distance Weighting (IDW) Interpolation Package

This package provides tools for three-dimensional spatial interpolation using
Inverse Distance Weighting (IDW) with advanced features including:
- Anisotropic power components
- Parameter optimization
- Ellipsoid search neighborhood for local interpolation
"""

__version__ = "0.1.1"
__author__ = "Pablo De Weerdt (SENSE-UGent)"

# Import main components (to be added when modules are created)
from .interpolation import interpolate_idw_3d
# from .optimization import optimize_parameters
from .utils import is_within_ellipsoid, filter_data

__all__ = [
    "__version__",
    "__author__",
    # Add module exports here as they are implemented
]
