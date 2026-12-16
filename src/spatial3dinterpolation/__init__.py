"""
Spatial3DInterpolation - 3D Inverse Distance Weighting (IDW) Interpolation Package

This package provides tools for three-dimensional spatial interpolation using
Inverse Distance Weighting (IDW) with advanced features including:
- Anisotropic power components
- Ellipsoid search neighborhood for local interpolation

It also provides conditioned Latin hypercube subsampling (cLHS) and
validation metrics.
"""

__version__ = "0.3.0"
__author__ = "Pablo De Weerdt (SENSE-UGent)"

from .interpolation import interpolate_idw_3d
from .clhs import clhs
from .validation import calculate_metrics
from .utils import (is_within_ellipsoid, filter_data, corrfunc, custom_hist, progress_bar,
                    plot_metric_grid, evaluate_continuous_replications, plot_relative_reduction,
                    fetch_from_zenodo)

__all__ = [
    "__version__",
    "__author__",
    "interpolate_idw_3d",
    "clhs",
    "is_within_ellipsoid",
    "filter_data",
    "corrfunc",
    "custom_hist",
    "progress_bar",
    "calculate_metrics",
    "plot_metric_grid",
    "evaluate_continuous_replications",
    "plot_relative_reduction",
    "fetch_from_zenodo",
]
