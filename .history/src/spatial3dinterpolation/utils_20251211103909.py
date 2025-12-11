"""
Utility functions for spatial operations.

This module provides helper functions for ellipsoid search neighborhoods,
distance calculations, and other spatial utilities.

Place your utility functions here.
"""

import numpy as np


def is_within_ellipsoid(points, center, search_radii):
    """
    Checks if a set of 3D points falls within the boundary defined by an 
    ellipsoid centered at 'center' with axes defined by 'search_radii'.
    (Paste the body of your is_within_ellipsoid_rework_2 function here)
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
