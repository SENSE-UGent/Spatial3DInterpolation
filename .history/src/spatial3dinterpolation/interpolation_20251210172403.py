"""
Core 3D Inverse Distance Weighting (IDW) interpolation module.

This module contains the main interpolation algorithms and classes
for performing 3D spatial interpolation.

"""

import numpy as np
# Import necessary helpers from the local package
from .utils import filter_data_by_xy_density, is_within_ellipsoid

def interpolate_idw_3d(data, grid_points, power_xy, power_z, max_points, min_points, search_radii, max_points_per_xy):
    """
    :param data: pandas DataFrame with the spatial data
    :param grid_points: pandas DataFrame with the locations for idw
    :param data_x_col: name of the x coordinate column
    :param data_y_col: name of the y coordinate column
    :param data_z_col: name of the z coordinate column
    :param grid_x_col: name of the x coordinate column for locations for idw
    :param grid_y_col: name of the y coordinate column for locations for idw
    :param grid_z_col: name of the z coordinate column for locations for idw
    :param o_col: name of the property column
    :param power_xy: power of the inverse distance weighting in the xy plane
    :param power_z: power of the inverse distance weighting in the z direction
    :param max_points: maximum number of points to use for idw 
    :param min_points: minimum number of points to use for idw
    :param search_radii: maximum anisotropic search radii
    :param max_points_per_xy: maximum number of points per unique (x,y) location
    :return: None
    grid_points['idw' + str(power) + o_col]: pandas DataFrame with the idw values
    """

    data = data.dropna(subset='o')
    data_full = data[['x', 'y', 'z', 'o']].values
    data_coords = data[['x', 'y', 'z']].values
    grid_coords = grid_points[['x', 'y', 'z']].values

    p_list = []

    for i in range(len(grid_coords)):

        grid_point = grid_coords[i]
        sorted_indices, closest_distances, sorted_points, within_ellipsoid_mask = is_within_ellipsoid_rework_2(
                data_coords,
                grid_point,
                search_radii
            )
        
        # print("valid neighbours mask", valid_neighbors_mask)

        near_data = sorted_points
        o_values_ellips = data_full[within_ellipsoid_mask, 3]
        o_values = o_values_ellips[sorted_indices]
        # print("near_data", near_data)
        n_near_data = len(near_data)
        # print("n_near_data", n_near_data)
        
        if n_near_data < min_points:
            
            # If no sufficient valid neighbors found, append NaN value
            p_list.append(np.nan)
            print("warning: insufficient points, a nan value was returned")

        else:

            # kdtree = KDTree(near_data)

            # # max_total_points = n_near_data

            # distances, indices = kdtree.query(grid_point, 
            #                                 #   k=max_total_points
            #                                   )
            
            filtered_indices = filter_data_rework_3(sorted_points, max_points_per_xy, max_points)
            # print(filtered_indices)

            filtered_distances = closest_distances[filtered_indices]
            # print("filtered_indices", filtered_indices)
            # print("filter_distances", filtered_distances)

            # Extract the corresponding data from data_coords using the valid_neighbors_indices
            valid_neighbors_data = sorted_points[filtered_indices, :]
            # print("valid_neighbors_data", valid_neighbors_data)

             #extract the o_values from data using the valid_neighbors_indices
            o_values = o_values[filtered_indices] # should be good
            # print("o_values", o_values)
            
            planar_distances = np.linalg.norm(valid_neighbors_data[:, 0:2] - grid_point[:2], axis=1)
            vertical_distances = np.abs(valid_neighbors_data[:, 2] - grid_point[2])
            # print("planar_distances", planar_distances)
            # print("vertical distances", vertical_distances)

            # if np.any(planar_distances == 0):

            #     planar_distances[planar_distances == 0] = np.nan
                
            # if np.any(vertical_distances == 0):

            #     vertical_distances[vertical_distances == 0] = np.nan

           # Calculate the inclination angle in radians (0° to 90°)
            inclination_angle = np.arctan2(vertical_distances, planar_distances)
            inclination_angle = np.degrees(inclination_angle)  # Convert to degrees
            # print("inclination angle", inclination_angle)

            # Calculate intermediate power values based on the inclination angle
            power = power_xy + (power_z - power_xy) * (inclination_angle / 90.0)
            # print("power", power)

            # Calculate the inverse squared distances with angle-dependent power
            inv_powered_distances = np.where(filtered_distances != 0, 1 / (filtered_distances ** power), 0)
            # print("inv_powered_distances", inv_powered_distances)

            # Normalize the weights
            sum_weights = np.nansum(inv_powered_distances)

            if np.isnan(sum_weights):
                print("Warning: A NaN weight was assigned")

            normalized_weights = inv_powered_distances / sum_weights

            # # NaN-policy, for observations (missing input data): create a mask to ignore missing values
            # invalid_mask = np.isnan(o_values)
            # masked_o = np.ma.masked_array(o_values, mask=invalid_mask)

            # # for missing weights
            # masked_weights = np.ma.masked_array(normalized_weights, mask=invalid_mask)

            # Calculate the weighted average
            weighted_average = np.ma.average(o_values, weights=normalized_weights)

            # Handle non-float results
            if not isinstance(weighted_average, float):

                weighted_average = np.nan
                print("Warning: A non-float value was averaged out")

            p_list.append(weighted_average)

            if np.isnan(weighted_average):
                print("Warning: A NaN value was averaged out")


    grid_points['p'] = p_list

    grid_points['p'].replace('--', np.nan, inplace=True)
