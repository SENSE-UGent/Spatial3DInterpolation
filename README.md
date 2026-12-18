# Spatial3DInterpolation

Spatial3DInterpolation package featuring a core three-dimensional Inverse Distance Weighting (IDW) interpolation algorithm. Includes advanced 3D features like anisotropic power components and an ellipsoid search neighborhood for local interpolation, as well as conditioned Latin hypercube subsampling (cLHS) and validation metrics.

## Features

- **3D Inverse Distance Weighting (IDW)**: Core interpolation algorithm for 3D spatial data
- **Anisotropic Power Components**: Support for direction-dependent weighting
- **Ellipsoid Search Neighborhood**: Advanced local interpolation with ellipsoidal search regions
- **Conditioned Latin Hypercube Sampling (cLHS)**: Representative subsampling with continuous and categorical covariates
- **Validation Metrics**: Error and correlation metrics for observed vs predicted values

## 📝 Citation

If you use the cLhss.py functions in your research, please cite the following paper:

**Full Reference:**
De Weerdt, P., Luca, S., Lin, L., Van De Vijver, E.(submitted). *Conditioned Subsampling of Legacy Boreholes for Subsurface Model Validation*. Geoscientific Model Development. \

If you use the derived dataset:

**Full Reference:**
De Weerdt, P., Luca, S., Lin, L., & Van De Vijver, E. (2026). Dataset for: Conditioned Subsampling of Legacy Boreholes for Subsurface Model Validation (Version 1.0.0) [Dataset]. Zenodo. \
**DOI:** (https://doi.org/10.5281/zenodo.21296214)

If you use the interpolation functions from interpolation.py in your research, please cite the following paper:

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

### Additional citations by feature

- **3D interpolation** (`interpolation.py` and the anisotropic IDW notebook): cite De Weerdt et al. (2025), listed above.
- **Conditional Latin hypercube sampling** (`clhs.py` and CLHS notebooks): also cite De Weerdt, Luca, Lin, and Van De Vijver (submitted), *Conditioned Subsampling of Legacy Boreholes for Subsurface Model Validation*, *Geoscientific Model Development*.

## Installation

### Requirements

- Python 3.12 (developed and tested with Python 3.12)
- The Python packages listed in `pyproject.toml`; they are installed automatically with pip (see below)

### Quick start (example notebooks)

Create a new environment, install the code with the example dependencies, and register the environment as a Jupyter kernel:

```bash
git clone https://github.com/SENSE-UGent/Spatial3DInterpolation.git
cd Spatial3DInterpolation
conda create -n spatial-interp-312 python=3.12
conda activate spatial-interp-312
pip install -e ".[examples]"
python -m ipykernel install --user --name spatial-interp-312
jupyter lab examples
```

Open the notebooks from the `examples` folder and select the `spatial-interp-312` kernel. Instead of conda, any Python 3.12 virtual environment works (`python -m venv .venv`).

### Other installation options

Only the code (no notebook dependencies):

```bash
pip install -e .
```

With development tools (testing, linting, etc.):

```bash
pip install -e ".[dev]"
```

## Example Notebooks

| Notebook | Content | Notes |
|---|---|---|
| `anisotropic_IDW_interp` | 3D anisotropic IDW interpolation | Synthetic data, no download |
| `1_data_preprocessing` | Preprocessing and exploratory analysis of the borehole data | |
| `2_cLhss` | Conditioned Latin hypercube subsampling | The full subsampling takes a few hours; its result is on Zenodo, so notebooks 3 to 5 do not need this run |
| `3_distribution_comparison` | Distributions of the subsamples | |
| `4_predictions` | Ordinary kriging predictions | Requires IsatisPy (see below) |
| `5_validation_visualisation` | Validation metrics and figures | Downloads the predictions (about 550 MB) |

## Example Data

The example notebooks download their data from Zenodo ([record 21296214](https://zenodo.org/records/21296214)) the first time they are run, and store them in `examples/Data/`. Set `CHECK_LOCAL = False` in a notebook to download the data again.

Notebook 4 (`4_predictions`) requires IsatisPy (Geovariances), which is not included in this repository and runs in its own environment. Its predictions are available on Zenodo, so the validation results (notebook 5) can be reproduced without IsatisPy.

## Project Structure

```
Spatial3DInterpolation/
├── src/spatial3dinterpolation/  # Main Python package source code
│   ├── __init__.py              # Package initialization (exports public functions)
│   ├── interpolation.py         # Core IDW3D interpolation algorithms
│   ├── clhs.py                  # Conditioned Latin hypercube sampling
│   ├── validation.py            # Validation metrics
│   └── utils.py                 # Utility functions (ellipsoid search, filtering, plotting)
├── examples/                    # Example Jupyter notebooks (data are downloaded from Zenodo)
├── tests/                       # Unit tests for core functions (run via pytest)
├── .gitignore                   # Files ignored by Git (e.g., virtual environments)
├── CITATION.cff                 # GitHub's standard citation file for paper reference
├── CHANGELOG.md                 # Version history and summary of changes (v0.1.1+)
├── LICENSE                      # Licensing information for the code (e.g., MIT)
├── pyproject.toml               # Modern package configuration (PEP 621) and tool settings (Black, MyPy)
└── README.md                    # This file (project entry point)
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

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Authors

Pablo De Weerdt (SENSE-UGent)

## Acknowledgements

AI tools GitHub Copilot, VSCode Auto Models and Claude (Anthropic, via Claude Code) were used in the development of this repository, including refactoring, checking and test runs of the code. The generated content was carefully implemented and reviewed by the author.
