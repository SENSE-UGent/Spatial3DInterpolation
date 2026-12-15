"""
Core 3D Inverse Distance Weighting (IDW) interpolation module.

This module contains the main interpolation algorithms and classes
for performing 3D spatial interpolation.

"""

import numpy as np
from .utils import filter_data, is_within_ellipsoid

def interpolate_idw_3d(data, grid_points, power_xy, power_z, max_points, min_points, search_radii, max_points_per_xy):
    """
    Anisotropic 3D inverse distance weighting, with a power that varies with
    the inclination between the xy-plane (power_xy) and the vertical (power_z).

    :param data: pandas DataFrame with the observations, with coordinate
        columns 'x', 'y', 'z' and the property column 'o'
    :param grid_points: pandas DataFrame with the locations for idw, with
        coordinate columns 'x', 'y', 'z'
    :param power_xy: power of the inverse distance weighting in the xy plane
    :param power_z: power of the inverse distance weighting in the z direction
    :param max_points: maximum number of points to use for idw
    :param min_points: minimum number of points to use for idw
    :param search_radii: maximum anisotropic search radii
    :param max_points_per_xy: maximum number of points per unique (x,y) location
    :return: None. The interpolated values are written to the column 'p' of
        grid_points
    """

    data = data.dropna(subset='o')
    data_full = data[['x', 'y', 'z', 'o']].values
    data_coords = data[['x', 'y', 'z']].values
    grid_coords = grid_points[['x', 'y', 'z']].values

    p_list = []

    for i in range(len(grid_coords)):

        grid_point = grid_coords[i]
        sorted_indices, closest_distances, sorted_points, within_ellipsoid_mask = is_within_ellipsoid(
                data_coords,
                grid_point,
                search_radii
            )

        near_data = sorted_points
        o_values_ellips = data_full[within_ellipsoid_mask, 3]
        o_values = o_values_ellips[sorted_indices]
        n_near_data = len(near_data)

        if n_near_data < min_points:

            # If no sufficient valid neighbors found, append NaN value
            p_list.append(np.nan)
            print("warning: insufficient points, a nan value was returned")

        else:

            filtered_indices = filter_data(sorted_points, max_points_per_xy, max_points)

            filtered_distances = closest_distances[filtered_indices]

            # Extract the corresponding data from data_coords using the valid_neighbors_indices
            valid_neighbors_data = sorted_points[filtered_indices, :]

            # Extract the corresponding o values
            o_values = o_values[filtered_indices]

            planar_distances = np.linalg.norm(valid_neighbors_data[:, 0:2] - grid_point[:2], axis=1)
            vertical_distances = np.abs(valid_neighbors_data[:, 2] - grid_point[2])

            # Inclination angle (0° to 90°)
            inclination_angle = np.arctan2(vertical_distances, planar_distances)
            inclination_angle = np.degrees(inclination_angle)

            # Calculate intermediate power values based on the inclination angle
            power = power_xy + (power_z - power_xy) * (inclination_angle / 90.0)

            # Inverse distances with angle-dependent power
            inv_powered_distances = np.where(filtered_distances != 0, 1 / (filtered_distances ** power), 0)

            # Normalize the weights
            sum_weights = np.nansum(inv_powered_distances)

            if np.isnan(sum_weights):
                print("Warning: A NaN weight was assigned")

            normalized_weights = inv_powered_distances / sum_weights

            # Calculate the weighted average
            weighted_average = np.ma.average(o_values, weights=normalized_weights)

            # Handle non-float results
            if not isinstance(weighted_average, float):

                weighted_average = np.nan
                print("Warning: A non-float value was averaged out")

            p_list.append(weighted_average)

            if np.isnan(weighted_average):
                print("Warning: A NaN value was averaged out")

    # store results in the grid_points DataFrame
    grid_points['p'] = p_list

    grid_points['p'].replace('--', np.nan, inplace=True)
