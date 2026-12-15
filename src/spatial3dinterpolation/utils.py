"""
Utility functions for spatial operations and plotting.

This module provides helper functions for ellipsoid search neighborhoods,
data filtering, progress bars and the plotting of validation results.
"""

import os
import shutil
import tempfile
import urllib.parse
import urllib.request
import zipfile

import numpy as np
import tqdm
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import pearsonr, wasserstein_distance
import matplotlib.transforms as mtransforms
import pandas as pd


def fetch_from_zenodo(file_path, zenodo_name, record_id, preview_token=None, extract_to=None, check_local=True):
    """
    Return file_path, downloading it from Zenodo first if it does not exist locally.

    If file_path does not exist, the file zenodo_name is downloaded from the
    Zenodo record. A zip file is extracted to extract_to: each zip file of the
    record contains one folder (e.g. 'input data/'), so file_path should point
    into that folder. Any other file (e.g. a parquet file) is saved as file_path.

    file_path: str, local path of the required file
    zenodo_name: str, name of the file in the Zenodo record: a zip file that contains file_path, or file_path itself
    record_id: str, Zenodo record ID
    preview_token: str, optional, preview token to access a draft (unpublished) record
    extract_to: str, optional, folder to extract the zip file to (default: current working directory)
    check_local: bool, optional, whether to check for the file locally before downloading (default: True)

    returns: file_path
    """
    if check_local and os.path.exists(file_path):
        print(f"{file_path} found locally")
        return file_path

    extract_to = os.getcwd() if extract_to is None else extract_to
    name = urllib.parse.quote(zenodo_name)
    if preview_token:
        url = f"https://zenodo.org/api/records/{record_id}/draft/files/{name}/content?token={preview_token}"
    else:
        url = f"https://zenodo.org/records/{record_id}/files/{name}?download=1"

    print(f"{file_path} not found or check_local is False, downloading '{zenodo_name}' from Zenodo record {record_id}...")
    if not zenodo_name.lower().endswith('.zip'):
        # Single file: download to a temporary name first, so an interrupted download is not taken for the file
        os.makedirs(os.path.dirname(file_path) or '.', exist_ok=True)
        with urllib.request.urlopen(url) as response, open(file_path + '.part', 'wb') as f:
            shutil.copyfileobj(response, f)
        os.replace(file_path + '.part', file_path)
        print(f"Saved '{zenodo_name}' as {file_path}")
        return file_path

    with tempfile.TemporaryFile() as tmp:
        with urllib.request.urlopen(url) as response:
            shutil.copyfileobj(response, tmp)
        with zipfile.ZipFile(tmp) as z:
            z.extractall(extract_to)
            if not os.path.exists(file_path):
                # The zip file has another folder structure: copy the file with the same name to file_path
                members = [m for m in z.namelist() if os.path.basename(m) == os.path.basename(file_path)]
                if members:
                    os.makedirs(os.path.dirname(file_path) or '.', exist_ok=True)
                    with z.open(members[0]) as src, open(file_path, 'wb') as dst:
                        shutil.copyfileobj(src, dst)
    print(f"Extracted '{zenodo_name}' to {extract_to}")

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"{file_path} is not in '{zenodo_name}' of Zenodo record {record_id}")
    return file_path


def is_within_ellipsoid(points, center, search_radii):
    """
    Checks if a set of 3D points falls within the boundary defined by an
    ellipsoid centered at 'center' with axes defined by 'search_radii'.

    points: numpy array of shape (n_points, 3) representing the 3D coordinates of the points
    center: tuple or list of length 3 representing the center of the ellipsoid (x_c, y_c, z_c)
    search_radii: tuple or list of length 3 representing the radii of the ellipsoid along each axis (r_x, r_y, r_z)

    returns: sorted_indices, closest_distances, sorted_points, within_ellipsoid_mask

    the sorted_indices are the indices of the points within the ellipsoid, sorted by their distance to the center.
    closest_distances are the Euclidean distances of the points within the ellipsoid to the center
    sorted_points are the points within the ellipsoid, sorted by their distance to the center
    within_ellipsoid_mask is a boolean array indicating which points are within the ellipsoid
    """
    x, y, z = points[:, 0], points[:, 1], points[:, 2]

    x_c, y_c, z_c = center

    # Compute squared distances without normalization
    x_dist = (x - x_c)**2
    y_dist = (y - y_c)**2
    z_dist = (z - z_c)**2

    squared_distances = x_dist + y_dist + z_dist

    ellipsoid_distances = x_dist/(search_radii[0]**2) + y_dist/(search_radii[1]**2) + z_dist/(search_radii[2]**2)

    # Create a boolean mask for points within the ellipsoid
    within_ellipsoid_mask = ellipsoid_distances <= 1

    points_within_ellipsoid = points[within_ellipsoid_mask]
    ellipsoid_distances = ellipsoid_distances[within_ellipsoid_mask]

    # Euclidean distances of the points within the ellipsoid
    euclidean_distances = np.sqrt(squared_distances[within_ellipsoid_mask])

    # Sort points within the ellipsoid by distance from the center
    sorted_indices = np.argsort(ellipsoid_distances)
    sorted_points = points_within_ellipsoid[sorted_indices]
    closest_distances = euclidean_distances[sorted_indices]

    return sorted_indices, closest_distances, sorted_points, within_ellipsoid_mask

def filter_data(sorted_points, max_points_per_xy, max_points):
    """
    Filters the sorted points to ensure that no more than 'max_points_per_xy' points are selected for each unique (x, y) combination, and that the total number of points does not exceed 'max_points'.

    sorted_points: numpy array of shape (n_points, 3) representing the 3D coordinates of the points, sorted by distance to the center
    max_points_per_xy: int, maximum number of points allowed for each unique (x, y) combination
    max_points: int, maximum total number of points allowed

    returns: selected_indices, a list of indices of the selected points from the original sorted_points array
    """

    selected_indices = []
    unique_combinations = {}

    if max_points_per_xy == max_points:
        selected_indices = list(range(min(sorted_points.shape[0], max_points)))
    else:
        total_points_selected = 0
        for idx in range(sorted_points.shape[0]):
            x, y = sorted_points[idx, 0], sorted_points[idx, 1]
            combination = (x, y)

            if combination not in unique_combinations:
                unique_combinations[combination] = 0

            if unique_combinations[combination] < max_points_per_xy and total_points_selected < max_points:
                unique_combinations[combination] += 1
                selected_indices.append(idx)
                total_points_selected += 1

                if total_points_selected >= max_points:
                    break

    return selected_indices

def corrfunc(x, y, hue=None, ax=None, **kws):
    '''Plot the correlation coefficient in the bottom left-hand corner of a plot.'''
    if hue is not None:
        hue_order = pd.unique(hue)
        color_dict = dict(zip(hue_order, sns.color_palette('tab10', hue_order.shape[0])))
        groups = x.groupby(hue)
        r_values = []
        for name, group in groups:
            mask = (~group.isnull()) & (~y[group.index].isnull())
            if mask.sum() > 0:
                r, _ = pearsonr(group[mask], y[group.index][mask])
                r_values.append((name, r))
        fontcolors = sns.color_palette('tab10', len(r_values))
    else:
        mask = (~x.isnull()) & (~y.isnull())
        if mask.sum() > 0:
            r, _ = pearsonr(x[mask], y[mask])
            text = f'ρ = {r:.2f}'
            fontcolors = 'black'
        else:
            text = ''
            fontcolors = 'black'

    ax = ax or plt.gca()
    if hue is not None:
        for i, (name, r) in enumerate(r_values):
            text_i = f'{name}: ρ = {r:.2f}'
            color_i = fontcolors[i]
            ax.annotate(text_i, xy=(.02, .98 - i * .06), xycoords='axes fraction', ha='left', va='top',
                        color=color_i, fontsize=10, bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha = 0.5))
    else:
        ax.annotate(text, xy=(.02, .98), xycoords='axes fraction',
                    ha='left', va='top',
                    color=fontcolors, fontsize=10, bbox=dict(boxstyle="round,pad=0.2", facecolor='white',
                    alpha = 0.5
                    ))

def custom_hist(x, **kwargs):
    """
    Custom histogram function that calculates optimal bins for the input data
    and passes them to seaborn's histplot function.

    If the data contains more than 5 ties (i.e., any value appears >5 times),
    it's treated as categorical and plotted as a discrete probability distribution
    using logarithmic native scale with rounded log values (1, 10, 100, etc.).
    Otherwise, it's treated as continuous and plotted with optimized binning.
    """
    # Remove NaNs
    x_clean = x.dropna()

    if len(x_clean) == 0:
        return

    # Count frequency of each value
    value_counts = x_clean.value_counts()
    max_frequency = value_counts.max()

    # Check if data is categorical (more than 5 ties)
    if max_frequency > 5:
        # Treat as categorical - plot probability for each unique value with log native scale
        value_counts_normalized = value_counts / len(x_clean)

        # Sort by index for native scale (preserving order of values)
        value_counts_normalized = value_counts_normalized.sort_index()

        # Get axis
        ax = kwargs.pop('ax', plt.gca())

        # Plot bars at native x-values (not categorical positions)
        values = value_counts_normalized.index.astype(float).values
        probabilities = value_counts_normalized.values

        ax.bar(values, probabilities, width=0.3, **kwargs)

        # Apply logarithmic scale to x-axis
        ax.set_xscale('log')

        # Set x-axis limits with log scale
        ax.set_xlim(values.min() / 1.5, values.max() * 1.5)

        # Generate rounded log scale ticks (powers of 10)
        min_val = values.min()
        max_val = values.max()

        # Get the order of magnitude
        min_order = int(np.floor(np.log10(min_val)))
        max_order = int(np.ceil(np.log10(max_val)))

        # Generate all powers of 10 in range
        log_ticks = [10**i for i in range(min_order, max_order + 1)]

        # Filter to those within the data range
        tick_positions = [t for t in log_ticks if t >= values.min() / 1.5 and t <= values.max() * 1.5]

        if not tick_positions:  # Fallback if no log ticks fit
            tick_positions = [values.min(), values.max()]

        tick_labels = [str(int(t)) for t in tick_positions]

        ax.set_xticks(tick_positions)
        ax.set_xticklabels(tick_labels)
        ax.set_ylabel('Probability')

    else:
        # Treat as continuous - use optimized binning
        _, bins = np.histogram(x_clean, bins='doane')

        # Pass the custom bins to seaborn's histplot
        sns.histplot(x, bins=bins, stat='probability', **kwargs)


def progress_bar(num,**progress_kwargs):
    """
    Creates a progress bar for tracking the progress of a long-running task.

    num: int, total number of iterations or tasks to track
    progress_kwargs: additional keyword arguments for customizing the progress bar appearance
    """
    # Add some keyword arguments for the progress bar if not included
    progress_kwargs["desc"] = progress_kwargs.get("desc", "Sensitivity analysis component progress")
    progress_kwargs["dynamic_ncols"] = progress_kwargs.get(
        "dynamic_ncols", True)
    progress_kwargs["bar_format"] = progress_kwargs.get(
        "bar_format", "{desc}:{percentage:3.0f}%|{bar}|{n_fmt}/{total_fmt}"
        " [Elapsed time: {elapsed_s}, ETA: {remaining_s}, {rate_fmt}"
        "{postfix}]")
    return tqdm.tqdm(total=num, **progress_kwargs)

def plot_metric_grid(
        results_df,
        metrics,
        y_axis_labels,
        palette,
        cov_legend_items,
        ideal_metric_vals,
        leg_results=None,
        xv_results=None,
        ncols=None,
        nrows=1,
        figsize=(15, 10),
        fill=None,  # None, 'IQR' or 'range'
        boxplots = True,
        annotate = False,
        color_legend = False,
        line_legend = False,
        axes = None
    ):

    '''
    Plots a grid of boxplots for the specified metrics from the results DataFrame.

    results_df: DataFrame containing the results to plot
    metrics: list of metric names to plot
    y_axis_labels: list of labels for the y-axes of the plots
    palette: color palette for the boxplots
    cov_legend_items: dictionary mapping covariate combinations to legend labels
    ideal_metric_vals: dictionary mapping metrics to their ideal values
    leg_results: DataFrame containing results for the "Pragmatic subsampling" line (optional)
    xv_results: DataFrame containing results for the "LOOXV" line (optional)
    ncols: number of columns in the grid (optional)
    nrows: number of rows in the grid (default is 1)
    figsize: tuple specifying the figure size (default is (15, 10))
    fill: str, 'IQR' or 'range' to fill boxplots based on dispersion (optional)
    boxplots: bool, whether to show boxplots (default is True)
    annotate: bool, whether to annotate the plots (default is False)
    color_legend: bool, whether to show a color legend for the covariates (default is False)
    line_legend: bool, whether to show a line legend for the threshold lines (default is False)
    axes: existing axes to plot in, one per metric (optional). Without axes, a new figure is created
    '''

    if ncols is None:
        ncols = int(len(metrics) / nrows)
        figsize=(20, 10*nrows)

    df = results_df.copy()

    # Keep only the covariate combinations present in the dataframe
    actual_covs = set(df["cov"].unique())

    # Keep only the dictionary keys that exist in the dataframe, preserving their order
    active_cov_keys = [k for k in cov_legend_items.keys() if k in actual_covs]
    active_cov_labels = [cov_legend_items[k] for k in active_cov_keys]

    print(f"Covariate combinations in the dataframe: {actual_covs}")
    print(f"Plotting order applied: {active_cov_keys}")

    sns.set_style("whitegrid")

    new_figure = axes is None
    if new_figure:
        fig, axes = plt.subplots(nrows, ncols, figsize=figsize, sharex=True)
    else:
        fig = np.ravel(axes)[0].figure
    axes = np.ravel(axes)

    # common kwargs only for boxplot
    common_kwargs = dict(
        data=df,
        x="percentages",
        order=sorted(df['percentages'].unique()),
        y=None,
        hue="cov",
        hue_order=active_cov_keys,
        palette=palette,
        gap=0.05
    )

    if boxplots == False:
            common_kwargs.update(
                flierprops=dict(markerfacecolor='none', markeredgecolor='none'),
                boxprops=dict(facecolor='none', edgecolor='none'),
                medianprops=dict(color='none'),
                whiskerprops=dict(color='none'),
                capprops=dict(color='none')
            )

    n_hues = len(active_cov_keys) # Update n_hues to reflect only the plotted boxes

    for i, metric in enumerate(metrics):
        print('plotting metric', metric)
        ax = axes[i]

        # BOX PLOT ----------------------------------------------------------
        common_kwargs["y"] = metric

        # add data check to avoid empty data error
        if df[metric].dropna().empty:
            ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
                    transform=ax.transAxes, fontsize=10)
            continue

        boxplot = sns.boxplot(ax=ax, **common_kwargs)

        # Extract unique covs strictly using the active subset order
        unique_covs = active_cov_keys
        unique_percs = sorted(df['percentages'].unique())
        n_covs = len(unique_covs)
        width = 0.8 / n_covs

        if fill != None:

            # CALCULATE DISPERSION BASED ON 'fill' ARGUMENT ---------------------
            if fill.upper() == 'IQR':
                q1 = df.groupby(['percentages', 'cov'])[metric].quantile(0.25)
                q3 = df.groupby(['percentages', 'cov'])[metric].quantile(0.75)
                dispersion = q3 - q1
            elif fill.lower() == 'range':
                d_min = df.groupby(['percentages', 'cov'])[metric].min()
                d_max = df.groupby(['percentages', 'cov'])[metric].max()
                dispersion = d_max - d_min
            else:
                raise ValueError("The 'fill' argument must be either 'IQR' or 'range'.")

            baseline_cov = '0' if '0' in df['cov'].values else 0

            # Map current box patches by their center x-coordinate
            box_dict = {}
            for p in ax.patches:
                if hasattr(p, 'get_path'):
                    extents = p.get_path().get_extents()
                    cx = (extents.xmin + extents.xmax) / 2
                elif hasattr(p, 'get_x'):
                    cx = p.get_x() + p.get_width() / 2
                else:
                    continue
                box_dict[cx] = p

            # BIDIRECTIONAL NORMALIZED TRANSPARENCY -----------------------------
            for j, cov_val in enumerate(unique_covs):
                for k, perc_val in enumerate(unique_percs):
                    expected_x = k + (j - n_covs/2 + 0.5) * width

                    if not box_dict:
                        continue

                    closest_cx = min(box_dict.keys(), key=lambda x: abs(x - expected_x))
                    if abs(closest_cx - expected_x) < 0.1:
                        box = box_dict[closest_cx]

                        try:
                            current_disp = dispersion.loc[(perc_val, cov_val)]
                            baseline_disp = dispersion.loc[(perc_val, baseline_cov)]

                            # Calculate raw difference
                            diff = current_disp - baseline_disp

                            # Get the extremes for this specific percentage group
                            all_disp_for_perc = dispersion.xs(perc_val, level='percentages')
                            max_diff = all_disp_for_perc.max() - baseline_disp
                            min_diff = all_disp_for_perc.min() - baseline_disp

                            # Two-way scaling anchored at 0.55
                            if diff == 0:
                                alpha = 0.55
                            elif diff > 0 and max_diff > 0:
                                norm_diff = diff / max_diff
                                alpha = 0.55 - (norm_diff * 0.45)
                            elif diff < 0 and min_diff < 0:
                                norm_diff = diff / min_diff
                                alpha = 0.55 + (norm_diff * 0.45)
                            else:
                                alpha = 0.55

                            alpha = max(0.1, min(1.0, alpha))

                            fc = box.get_facecolor()
                            r, g, b = fc[:3]

                            box.set_facecolor((r, g, b, alpha))
                            box.set_edgecolor((r, g, b, 1.0))
                            box.set_linewidth(1.0)
                        except KeyError:
                            pass

        # Define the "ink" colors based on the toggle before the loop
        dot_color = 'black' if boxplots else 'none'
        text_color = 'black' if boxplots else 'none'
        bbox_face = 'white' if boxplots else 'none'
        bbox_edge = 'none'

        # CALCULATE MEAN DOTS CENTERED IN BOXPLOTS --------------------------
        mean_data = df.groupby(['percentages', 'cov'])[metric].mean().reset_index()
        max_data = df.groupby(['percentages', 'cov'])[metric].max().reset_index()

        for j, cov_val in enumerate(unique_covs):
            cov_data = mean_data[mean_data['cov'] == cov_val]
            max_cov_data = max_data[max_data['cov'] == cov_val]
            x_positions = [k + (j - n_covs/2 + 0.5) * width for k in range(len(unique_percs))]

            y_values = [cov_data[cov_data['percentages'] == p][metric].values[0]
                        if not cov_data[cov_data['percentages'] == p].empty else None
                        for p in unique_percs]
            y_values_max = [max_cov_data[max_cov_data['percentages'] == p][metric].values[0]
                        if not max_cov_data[max_cov_data['percentages'] == p].empty else None
                        for p in unique_percs]

            valid_positions = [(x, y, z) for x, y, z in zip(x_positions, y_values, y_values_max) if y is not None]

            if valid_positions:
                x_pos, y_pos, z_pos = zip(*valid_positions)

                # Plot dots using the variable ink color
                ax.scatter(x_pos, y_pos,
                        color=dot_color,  # 'none' hides the dots
                        marker='D', s=25, zorder=10, edgecolors='none', linewidths=1.0)

                if annotate == False:
                    text_color = 'none'
                    bbox_face = 'none'
                    bbox_edge = 'none'
                # Plot annotations using the variable ink color
                ax.annotate(active_cov_labels[j],
                    xy=(x_pos[0], z_pos[0]),
                    xycoords='data',
                    xytext=(0, 10),
                    textcoords='offset points',
                    ha='center', va='bottom',
                    color=text_color,  # 'none' hides the text
                    fontsize=18,
                    bbox=dict(boxstyle="round,pad=0.2", facecolor=bbox_face, edgecolor=bbox_edge))

        if leg_results is not None and not leg_results.empty:
            threshold_leg = leg_results[metric].iloc[0]
            ax.axhline(y=threshold_leg, color='red', linestyle='--', linewidth=1.5, label='Pragmatic subsampling')

        if xv_results is not None and not xv_results.empty:
            threshold_xvbuff = xv_results[metric].iloc[0]
            ax.axhline(y=threshold_xvbuff, color='green', linestyle='--', linewidth=1.5, label='LOOXV')

        ideal_metric_val = ideal_metric_vals[metric]

        ax.axhline(y=ideal_metric_val, color = 'black', linewidth = 2.0, label = 'Ideal metric value')

        ax.set_ylabel(y_axis_labels[i], fontsize=20)

        perc_vals = df["percentages"].unique()
        ax.set_xticks(range(len(perc_vals)))
        ax.set_xticklabels([f"{p}%" for p in perc_vals], fontsize=20)

        if i < 4:
            ax.set_xlabel("")
        else:
            ax.set_xlabel("Validation subsample size")
            y_ticks = ax.get_yticks()
            ax.set_yticklabels([f"{y:.2f}" for y in y_ticks])

        # ROTATED HORIZONTAL LEGEND (TEXT ABOVE BOXES) -----------------------
        if i == len(metrics)-1:
            handles, labels = ax.get_legend_handles_labels()

            dummy_labels = ["   "] * n_hues

            leg = ax.legend(
                handles=handles[:n_hues],
                labels=dummy_labels,
                title="Conditioning covariates",
                ncol=n_hues,         # Force 1 row
                fontsize=12,
                title_fontsize=14,
                handlelength=1.0,    # Box width
                handleheight=2.5,    # Box height (creates a vertical rectangle / 90° box)
                columnspacing=0.2,
                handletextpad=0.5,
                borderpad=1.0        # Extra padding inside the frame to fit the rotated text
            )

            # Use the active labels so we only pair text with bars that actually plotted
            for text, real_label in zip(leg.get_texts(), active_cov_labels):
                text.set_text(real_label)
                text.set_rotation(90)
                text.set_ha('center')
                text.set_va('bottom') # Anchor text at its baseline

                dx_inches = -12 / 72.0
                dy_inches = 17 / 72.0

                shift = mtransforms.ScaledTranslation(dx_inches, dy_inches, fig.dpi_scale_trans)
                text.set_transform(text.get_transform() + shift)

                # Ignore the text extent, so that all columns keep the same width
                text.get_window_extent = lambda *args, **kwargs: mtransforms.Bbox.from_bounds(0, 0, 0, 0)

            handles, labels = ax.get_legend_handles_labels()

            # Labels of the reference-value legend
            target_labels = ['Pragmatic subsampling', 'LOOXV', 'Ideal metric value']

            # Extract the handles by label (avoids duplicates)
            handle_dict = dict(zip(labels, handles))
            new_handles = [handle_dict[l] for l in target_labels if l in handle_dict]
            new_labels = [l for l in target_labels if l in handle_dict]

            # Keep the boxplot legend before it is replaced
            boxplot_legend = ax.get_legend()

            # Separate legend for the reference lines
            line_lgnd = ax.legend(new_handles, new_labels,
                                    bbox_to_anchor=(0.575, 0.835),
                                    title="Reference values",
                                    title_fontsize = 14,
                                    fontsize = 12
                                    )
            if line_legend == False:
                ax.get_legend().remove()

            # Add the original boxplot legend back to the axis
            if boxplot_legend and boxplots != False and color_legend == True:
                ax.add_artist(boxplot_legend)

        else:
            if ax.get_legend() is not None:
                ax.get_legend().remove()
    if new_figure:
        fig.subplots_adjust(top=0.25)
        plt.tight_layout(rect=[0, 0, 1, 0.96])
    return fig, axes


def evaluate_continuous_replications(pop_df, samp_df, continuous_cols, seed=1671):
    """
    Evaluates how well a cLHS sample replicates continuous distributions
    compared to a Simple Random Sample baseline.

    Plots the ECDF of the population, a random sample of the same size and the
    cLHS sample for each column, with their Wasserstein distances (WD) to the
    population.

    pop_df: DataFrame with the full population
    samp_df: DataFrame with the cLHS sample
    continuous_cols: list of column names to compare
    seed: random state of the random sample
    """
    # random subsample
    subsample_size = len(samp_df)
    random_sample = pop_df.sample(n=subsample_size, random_state=seed)

    n_cols = len(continuous_cols)
    fig, axes = plt.subplots(1, n_cols, figsize=(6 * n_cols, 5))

    if n_cols == 1: axes = [axes]

    for i, col in enumerate(continuous_cols):
        pop_vals = pop_df[col].dropna().values
        samp_vals = samp_df[col].dropna().values
        rand_vals = random_sample[col].dropna().values

        # 1. Calculate the Wasserstein Distances
        wd_clhs = wasserstein_distance(pop_vals, samp_vals)
        wd_rand = wasserstein_distance(pop_vals, rand_vals)

        # 2. Calculate ECDF coordinates
        x_pop = np.sort(pop_vals)
        y_pop = np.arange(1, len(pop_vals) + 1) / len(pop_vals)

        x_samp = np.sort(samp_vals)
        y_samp = np.arange(1, len(samp_vals) + 1) / len(samp_vals)

        x_rand = np.sort(rand_vals)
        y_rand = np.arange(1, len(rand_vals) + 1) / len(rand_vals)

        # 3. Plotting
        ax = axes[i]

        # Population as a smooth, solid background line
        ax.plot(x_pop, y_pop, label=f'Population',
                color='black', linewidth=2.5, zorder=1)

        # Random sample as a dotted blue line
        ax.step(x_rand, y_rand, label=f'Random (WD={wd_rand:.2f})',
                color='blue', linestyle=':', linewidth=2, where='post', zorder=2)

        # cLHS Sample as a dashed red line
        ax.step(x_samp, y_samp, label=f'cLHS (WD={wd_clhs:.2f})',
                color='red', linestyle='--', linewidth=2.5, where='post', zorder=3)

        ax.set_title(f"{col}")
        ax.set_xlabel(f"{col} Values")
        ax.set_ylabel("Cumulative Probability")

        # The legend shows which WD score is lower (better)
        ax.legend(loc='lower right')
        ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.show()


def plot_relative_reduction(relative_reduction_df, stats, palette, metrics_to_plot,
                            cov_order, cov_legend_items):
    """
    Plot relative reductions for multiple statistics relative to the random
    covariate baseline.

    relative_reduction_df: DataFrame with the columns 'metric', 'cov',
        'percentages' and 'relative_reduction_<stat>' for each stat
    stats: list of statistics to plot, e.g. ['variance', 'IQR']
    palette: color palette for the covariate combinations
    metrics_to_plot: list of metric names to plot
    cov_order: covariate combinations to plot, in order
    cov_legend_items: dictionary mapping covariate combinations to legend labels

    Returns
    -------
    fig, axes, relative_reduction_df
    """
    key_columns = ['metric', 'cov', 'percentages']

    fig, axes = plt.subplots(
        nrows=len(stats),
        ncols=len(metrics_to_plot),
        figsize=(18, 8),
        sharex=True,
        sharey=True
    )

    axes = np.asarray(axes).reshape(len(stats), len(metrics_to_plot))

    # Plot the merged reduction columns
    for row_index, stat in enumerate(stats):
        reduction_column = f'relative_reduction_{stat}'

        for column_index, metric in enumerate(metrics_to_plot):
            ax = axes[row_index, column_index]

            subset = relative_reduction_df[
                relative_reduction_df['metric'] == metric
            ].copy()

            sns.barplot(
                data=subset,
                x='percentages',
                y=reduction_column,
                hue='cov',
                hue_order=cov_order,
                palette=palette,
                dodge=True,
                ax=ax
            )

            if row_index == 0:
                ax.set_title(metric, fontsize=20)

            ax.set_ylabel(f'{stat} reduction [%]', fontsize=20)
            ax.set_xlabel('')
            ax.set_xticks(range(len(sorted(subset['percentages'].unique()))))
            ax.set_xticklabels(
                [
                    f"{percentage}%"
                    for percentage in sorted(subset['percentages'].unique())
                ],
                fontsize=20
            )
            ax.axhline(
                0,
                color='black',
                linewidth=0.8,
                linestyle='--'
                )
            ax.tick_params(axis='x', rotation=0)

            # Keep only the legend on the bottom-right subplot
            if not (
                row_index == len(stats) - 1 and
                column_index == len(metrics_to_plot) - 1
            ):
                legend = ax.get_legend()
                if legend is not None:
                    legend.remove()

    # Single rotated legend on the bottom-right subplot
    legend_ax = axes[-1, -1]
    handles, labels = legend_ax.get_legend_handles_labels()

    dummy_labels = ['   '] * len(handles)

    legend = legend_ax.legend(
        handles=handles,
        labels=dummy_labels,
        title='Conditioning covariates',
        ncol=len(cov_order),
        fontsize=12,
        title_fontsize=14,
        handlelength=1.0,
        handleheight=2.5,
        columnspacing=0.2,
        handletextpad=0.5,
        labelspacing=1.5,
        borderpad=1.0,
        loc='upper center',
        bbox_to_anchor=(0.7, 1.0),
        frameon=True
    )

    for text, cov in zip(legend.get_texts(), cov_order):
        text.set_text(cov_legend_items.get(cov, cov))
        text.set_rotation(90)
        text.set_ha('center')
        text.set_va('bottom')

        shift = mtransforms.ScaledTranslation(
            -12 / 72.0,
            17 / 72.0,
            fig.dpi_scale_trans
        )
        text.set_transform(text.get_transform() + shift)

    plt.tight_layout()

    return fig, axes, relative_reduction_df
