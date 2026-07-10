"""
Utility functions for spatial operations.

This module provides helper functions for ellipsoid search neighborhoods,
distance calculations, and other spatial utilities.

Place your utility functions here.
"""

import numpy as np
import tqdm
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import pearsonr
import matplotlib.transforms as mtransforms
import pandas as pd
import warnings
import matplotlib as mpl
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import matplotlib.lines as mlines


def is_within_ellipsoid(points, center, search_radii):
    """
    Checks if a set of 3D points falls within the boundary defined by an 
    ellipsoid centered at 'center' with axes defined by 'search_radii'.
    (Paste the body of your is_within_ellipsoid_rework_2 function here)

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
    # print(ellipsoid_distances)

    # # Create an array of distances for all points within the ellipsoid
    euclidean_distances = np.sqrt(squared_distances[within_ellipsoid_mask])

    # Sort points within the ellipsoid by distance from the center
    sorted_indices = np.argsort(ellipsoid_distances)
    # print(sorted_indices)
    sorted_points = points_within_ellipsoid[sorted_indices]
    closest_distances = euclidean_distances[sorted_indices]
    # sorted_distances = np.argsort(closest_distances)
    
    # print("sorted distances", sorted_distances)
    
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

# custom wrapper function
def custom_hist(x, **kwargs):
    """
    Custom histogram function that calculates optimal bins for the input data
    and passes them to seaborn's histplot function.
    """
    # Calculate optimal bins for this specific variable, ignoring NaNs
    _, bins = np.histogram(x.dropna(), bins='doane' #'fd'
        )
    
    # Pass the custom bins to seaborn's histplot
    sns.histplot(x, bins=bins, stat = 'probability', **kwargs             
    # color='black',
    #         fill=False, 
    )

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
        leg_results = [],
        xv_results = [], 
        ncols=None,
        nrows=1,
        figsize=(15, 10),
        fill= None, #'IQR',  'range'
        boxplots = True,
        annotate = False,
        color_legend = False,
        line_legend = False
    ):

    '''
    Plots a grid of boxplots for the specified metrics from the results DataFrame.

    results_df: DataFrame containing the results to plot
    metrics: list of metric names to plot
    y_axis_labels: list of labels for the y-axes of the plots
    palette: color palette for the boxplots
    cov_legend_items: dictionary mapping covariate combinations to legend labels
    ideal_metric_vals: dictionary mapping metrics to their ideal values
    leg_results: DataFrame containing results for the "Validate with new data" line (optional)
    xv_results: DataFrame containing results for the "XV" line (optional)
    ncols: number of columns in the grid (optional)
    nrows: number of rows in the grid (default is 1)
    figsize: tuple specifying the figure size (default is (15, 10))
    fill: str, 'IQR' or 'range' to fill boxplots based on dispersion (optional)
    boxplots: bool, whether to show boxplots (default is True)
    annotate: bool, whether to annotate the plots (default is False)
    color_legend: bool, whether to show a color legend for the covariates (default is False)
    line_legend: bool, whether to show a line legend for the threshold lines (default is False)
    '''
    

    if ncols is None:
        ncols = int(len(metrics) / nrows)
        figsize=(20, 10*nrows)

    df = results_df.copy()

    # --- FILTERING LOGIC ---
    actual_covs = set(df["cov"].unique())
    
    # Keep only the dictionary keys that exist in the dataframe, preserving their order
    active_cov_keys = [k for k in cov_legend_items.keys() if k in actual_covs]
    active_cov_labels = [cov_legend_items[k] for k in active_cov_keys]
    
    print(f"Covariate combinations in the dataframe: {actual_covs}")
    print(f"Plotting order applied: {active_cov_keys}")
    # ---------------------------

    sns.set_style("whitegrid")

    fig, axes = plt.subplots(nrows, ncols, figsize=figsize, sharex=True)
    if nrows * ncols == 1:
        axes = [axes]
    else:
        axes = axes.flatten()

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
                # DO NOT USE showfliers=False! It changes the data limits.
                # Instead, plot the outliers but make them invisible:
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

        # handles, labels = ax.get_legend_handles_labels()

        # metric = metrics[i]
        # print(metric)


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

        # CALCULATE MEAN DOTS CENTERED IN BOXPLOTS --------------------------
        # if boxplots == True:

        # Define the "ink" colors based on the toggle before the loop
        dot_color = 'black' if boxplots else 'none'
        text_color = 'black' if boxplots else 'none'
        bbox_face = 'white' if boxplots else 'none'
        bbox_edge = 'none' # Always none, or 'black' if you originally wanted a border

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
                        color=dot_color,  # 'none' makes it mathematically present but invisible
                        marker='D', s=25, zorder=10, edgecolors='none', linewidths=1.0)

                if annotate == False:
                    print('setting text_color to transparent')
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
                    color=text_color, # 'none' makes text invisible
                    fontsize=18, 
                    bbox=dict(boxstyle="round,pad=0.2", facecolor=bbox_face, edgecolor=bbox_edge))



        if not leg_results.empty:
            print('plotting legnew results')
            threshold_leg = leg_results[metric].iloc[0]
            ax.axhline(y=threshold_leg, color='red', linestyle='--', linewidth=1.5, label='Validate with new data')

        if not xv_results.empty:
            print('plotting xv results')
            threshold_xvbuff = xv_results[metric].iloc[0]
            ax.axhline(y=threshold_xvbuff, color='green', linestyle='--', linewidth=1.5, label='XV') #buff
            
        ideal_metric_val = ideal_metric_vals[metric]
        # threshold_xv = results_XV[results_XV.feature == feature][metric].iloc[0]
        
        # print(threshold)
        
        # ax.axhline(y=threshold_xv, color='blue', linestyle='--', linewidth=1.5, label='XV')
        

        ax.axhline(y=ideal_metric_val, color = 'black', linewidth = 2.0, label = 'Ideal metric value')

        # # CLEANUP AXIS -------------------------------------------------------
        # # 3. Lock the axes! This prevents Matplotlib from collapsing the empty space.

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
        # # ROTATED HORIZONTAL LEGEND (TEXT ABOVE BOXES) -----------------------
        # print(len(metrics)-1)
        # if i == len(metrics)-1:
        #     handles, labels = ax.get_legend_handles_labels()
            
        #     dummy_labels = ["   "] * n_hues
            
        #     leg = ax.legend(
        #         handles=handles,
        #         labels=dummy_labels,
        #         # FIX 1: Add newlines to the title. This pushes the colored handles down, 
        #         # creating an empty vertical pocket inside the frame for your shifted text!
        #         title="Conditioning covariates\n\n", 
        #         ncol=n_hues,         
        #         fontsize=20,
        #         title_fontsize=24,
        #         handlelength=1.0,    
        #         handleheight=2.5,    
        #         handletextpad=-1,   
        #         columnspacing=2.0,   # Tweak this to increase/decrease the equal gap between handles
        #         borderpad=1.0,       
        #         bbox_to_anchor=(-0.5, 1.3)
        #     )

        #     # 2. Calculate the shift
        #     shift_x_points = -(1.0 * 20) / 2.0  
        #     shift_y_points = 35 

        #     dx_inches = shift_x_points / 72.0
        #     dy_inches = shift_y_points / 72.0
        #     shift = mtransforms.ScaledTranslation(dx_inches, dy_inches, fig.dpi_scale_trans)

        #     # 3. Apply text, shift, and override layout bounds
        #     for text, real_label in zip(leg.get_texts(), active_cov_labels):
        #         text.set_text(real_label)
        #         text.set_ha('center')
        #         text.set_va('bottom')
        #         text.set_transform(text.get_transform() + shift)
                
                # FIX 2: Trick Matplotlib into thinking this text is 0 pixels wide.
                # This prevents the varying word lengths from ruining your mathematically equal columns!
                text.get_window_extent = lambda *args, **kwargs: mtransforms.Bbox.from_bounds(0, 0, 0, 0)
            
            handles, labels = ax.get_legend_handles_labels()
    
            # Define the exact labels you want in the separate legend
            target_labels = ['Validate with new data', 'XV', 'Ideal metric value']
            
            # Use a dictionary to extract handles (this automatically prevents duplicates)
            handle_dict = dict(zip(labels, handles))
            new_handles = [handle_dict[l] for l in target_labels if l in handle_dict]
            new_labels = [l for l in target_labels if l in handle_dict]
        
            # 1. Grab the existing boxplot legend BEFORE overwriting it
            boxplot_legend = ax.get_legend()
            # if boxplots == False:
            #     ax.get_legend().remove()
            # 2. Create the new separate legend for your threshold lines
            # (Note: bbox_to_anchor pushes it outside the plot so they don't overlap)
            line_lgnd = ax.legend(new_handles, new_labels, 
                                    # loc='best', 
                                    bbox_to_anchor=(0.575, 0.835),
                                    title="Reference values",
                                    title_fontsize = 14,
                                    fontsize = 12
                                    )
            if line_legend == False:
                ax.get_legend().remove()
            
            # 3. Add the original boxplot legend back to the axis
            if boxplot_legend and boxplots != False and color_legend == True:
                ax.add_artist(boxplot_legend)

        else:
            if ax.get_legend() is not None:
                ax.get_legend().remove()
    # 2. Adjust the right margin of the figure to leave empty space for the legend
    fig.subplots_adjust(top=0.25)
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    return fig, axes