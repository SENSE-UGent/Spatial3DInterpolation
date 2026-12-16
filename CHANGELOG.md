# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.0] - 2026-12-16

### Added
- `utils.fetch_from_zenodo`: downloads the example data from Zenodo (single files or zip archives, optional preview token for draft records) and skips the download when the file is already available locally (`check_local`).
- `utils.evaluate_continuous_replications` and `utils.plot_relative_reduction` for the comparison of subsample distributions and of the variation reduction of validation metrics.
- `utils.plot_metric_grid`: optional `axes` argument to draw the grid in an existing figure.
- Example notebook `4_predictions`: ordinary kriging predictions with IsatisPy (not included in this repository).
- Example notebook `3_distribution_comparison`: Wasserstein distance between the target feature distribution of each validation subsample and the global distribution.
- README section on the example data.

### Changed
- `clhs.py`: reworked cLHS implementation.
    - The correlation objective uses all numeric predictors (continuous and integer).
    - Automatic objective weights (`weights='auto'`) based on the shares of continuous, categorical and numeric predictors.
    - The objective per sample keeps its sign for categorical predictors, so that samples of under-represented classes are not selected for removal; ties between the worst samples are broken at random.
    - Stopping criteria are evaluated on the accepted state, and the result is built once at the end.
- Example data are downloaded from Zenodo instead of being stored with the examples.
- Example notebooks renamed to `... (DW et al. submitted).ipynb`; the citation of the cLHS paper reads "submitted".
- File paths in the example notebooks use `os.path.join`, so the notebooks also run on macOS and Linux.
- `pyproject.toml`: licence given as SPDX expression (`license = "MIT"`, requires setuptools >= 77); description and keywords include cLHS and validation.
- README: quick start for the environment and Jupyter kernel, and an overview of the example notebooks.

### Removed
- `optimization.py` (empty placeholder module).
- `clhs.counts_matrix` and `clhs.continuous_objective_func` (replaced by the reworked objective function).

### Fixed
- Number of covariates used for the marker size in the validation figures of notebook 5.

## [0.2.0] - 2026-07-08

### Added
- `clhs.py`: conditioned Latin hypercube subsampling (cLHS).
- `validation.py`: validation metrics for the sensitivity analysis framework.
- `utils.py`: additional functions for plotting and processing.
- Example notebooks for data preprocessing, cLHS, distribution comparison and validation visualisation.

## [0.1.1] - 2025-12-11

### Added
- Core 3D Inverse Distance Weighting (IDW) algorithm (`interpolate_idw_3d`) with anisotropic power components.
- Modules `interpolation.py` (core algorithm), `optimization.py` (placeholder) and `utils.py` (geometric helper functions such as `is_within_ellipsoid`).
- Core dependencies (`numpy`, `scipy`) and development tools (`pytest`, `black`, `mypy`).
- `README.md`, `CITATION.cff` and docstrings referencing the published methodology.

### Changed
- Python requirement raised to 3.12 (NumPy >= 1.26.0, SciPy >= 1.12.0).

### Fixed
- Missing `import numpy as np` in `utils.py`.

## [0.1.0] - 2025-12-10

### Added
- Initial package structure with `pyproject.toml` (PEP 621) and the `src/` layout.
- Basic test infrastructure with pytest.
