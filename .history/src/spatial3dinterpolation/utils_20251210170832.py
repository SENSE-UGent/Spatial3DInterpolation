"""
Utility functions for spatial operations.

This module provides helper functions for ellipsoid search neighborhoods,
distance calculations, and other spatial utilities.

Place your utility functions here.
"""

def is_within_ellipsoid_rework_2(points, center, search_radii):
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

def anisotropic_distance(point1, point2, power_components):
    """
    Calculate anisotropic distance between two points.
    """
    pass
