# functions to calculate validation metrics for observed vs predicted values


# to do, implement rejection 
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr


def calculate_metrics(observed, predicted, uncertainty=None, bound='clip'):
    """
    Calculate validation metrics for observed vs predicted values.
    observed: array-like, observed values
    predicted: array-like, predicted values
    uncertainty: array-like, uncertainty values (optional)
    bound: str, 'clip' to clip predicted values to [0.01, 100], 'nan' to set out-of-bounds values to NaN
    Returns a dictionary of calculated metrics.

    """
    # if predicted or observed is nan then residuals is nan
    # Handle NaN values explicitly before calculating residuals
    # Create a mask for valid (non-NaN) pairs
    # Bound predicted values: replace <0.01 with 0.01 and >100 with 100
    if bound == 'clip':
        predicted = predicted.clip(lower=0.01, upper=100)
        # print('clipping to boundary values')
    # predicted = predicted.where(predicted <= 100, 100)
    else:
        predicted = predicted.where((predicted >= 0.01) & (predicted <= 100), np.nan)
        # print('replacing values outside of boundaries by nan')
    valid_mask = predicted.notna() & observed.notna()

    # Calculate residuals only for valid pairs
    residuals = predicted[valid_mask] - observed[valid_mask]
    n_points = len(residuals)

    # calculate relative variance:
    relative_variances = (residuals**2) / (uncertainty[valid_mask]**2)

    # Optional: track number of invalid points for reporting
    n_invalid = (~valid_mask).sum()
    # if n_invalid > 0:
        # print(f'Number of invalid (NaN) points: {n_invalid}')

    # residuals = predicted - observed
    n_points = len(residuals)
    
    metrics = {
        'MPE': residuals.mean(),
        'MSPE': (residuals**2).mean(),
        'RMSPE': np.sqrt((residuals**2).mean()),
        'MAPE': np.abs(residuals).mean(),
        'MEDAPE': np.median(np.abs(residuals)),
        'RV': relative_variances.mean()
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

results_dir = r'C:\Users\pdweerdt\Documents\Repos\Spatial3DInterpolation\examples\Data\Predicted'
val_files = {}