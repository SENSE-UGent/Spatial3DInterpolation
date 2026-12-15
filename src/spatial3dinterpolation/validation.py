"""
Validation metrics for observed vs predicted values.
"""

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr


def calculate_metrics(observed, predicted, uncertainty=None, bound='clip'):
    """
    Calculate validation metrics for observed vs predicted values.
    observed: array-like, observed values
    predicted: array-like, predicted values
    uncertainty: array-like, uncertainty values (optional). Without it, the
        relative variance 'RV' is NaN
    bound: str, 'clip' to clip predicted values to [0.01, 100], 'nan' to set out-of-bounds values to NaN
    Returns a dictionary of calculated metrics.

    """
    # Bound the predicted values to [0.01, 100]: clip them, or set values
    # outside the bounds to NaN
    if bound == 'clip':
        predicted = predicted.clip(lower=0.01, upper=100)
    else:
        predicted = predicted.where((predicted >= 0.01) & (predicted <= 100), np.nan)

    # Mask of valid (non-NaN) pairs
    valid_mask = predicted.notna() & observed.notna()

    # Calculate residuals only for valid pairs
    residuals = predicted[valid_mask] - observed[valid_mask]

    # calculate relative variance (requires the uncertainty)
    if uncertainty is not None:
        relative_variance = ((residuals**2) / (uncertainty[valid_mask]**2)).mean()
    else:
        relative_variance = np.nan

    metrics = {
        'MPE': residuals.mean(),
        'MSPE': (residuals**2).mean(),
        'RMSPE': np.sqrt((residuals**2).mean()),
        'MAPE': np.abs(residuals).mean(),
        'MEDAPE': np.median(np.abs(residuals)),
        'RV': relative_variance
    }

    # Calculate correlations for non-null data
    valid_data = pd.DataFrame({'obs': observed, 'pred': predicted}).dropna()
    if len(valid_data) > 1:
        metrics['PearsonCorr'], _ = pearsonr(valid_data['obs'], valid_data['pred'])
        metrics['SpearmanCorr'], _ = spearmanr(valid_data['obs'], valid_data['pred'])
        metrics['RelativeNNA'] = 1 - (len(valid_data) / len(observed.dropna()))
    else:
        metrics['PearsonCorr'] = np.nan
        metrics['SpearmanCorr'] = np.nan
        metrics['RelativeNNA'] = 1.0

    return {k: round(v, 4) for k, v in metrics.items()}
