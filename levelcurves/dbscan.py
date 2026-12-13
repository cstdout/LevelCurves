from .point import Point, distance


def get_point_neighbours(all_points, point: Point, eps):
    """
    Finds neighbours for the specified point.
    :param all_points: points that should be clustered.
    :param point: point for which to find neighbours
    :param eps: maximum distance between two points for them to be considered neighbors.
    :return: list of point neighbours.
    """
    neighbours = []
    for q in all_points:
        if distance(point, q) <= eps:
            neighbours.append(q)
    return neighbours


def dbscan(all_points, eps=1.0, min_pts=2, include_noise=False):
    """
    Implementation of "Density-Based Spatial Clustering of Applications with Noise" algorithm.
    Finds core points of high density and expands clusters from them.
    :param all_points: points that should be clustered.
    :param eps: maximum distance between two points for them to be considered neighbors.
    :param min_pts: number points in a cluster for a point to be considered as a core point.
    :param include_noise: true if necessary to include points that are considered as noise.
    :return: dictionary where key is a cluster id, value - points that belong to the cluster.
    """
    cluster_id = -1
    for point in all_points:
        if not point.is_visited:
            point.is_visited = True
            point_neighbours = get_point_neighbours(all_points, point, eps)
            if len(point_neighbours) < min_pts:
                point.cluster_id = Point.NOISE_CLUSTER_ID
            else:
                cluster_id += 1
                point.cluster_id = cluster_id
                seed_set = []
                for p in point_neighbours:
                    seed_set.append(p)

                for q in seed_set:
                    if not q.is_visited:
                        q.is_visited = True
                        point_neighbours.clear()
                        point_neighbours = get_point_neighbours(all_points, q, eps)
                        if len(point_neighbours) >= min_pts:
                            for p in point_neighbours:
                                seed_set.append(p)

                    if q.cluster_id == Point.NOT_ASSIGNED_TO_CLUSTER:
                        q.cluster_id = cluster_id
                seed_set.clear()
                point_neighbours.clear()

    res = {}
    for p in all_points:
        if not include_noise and p.cluster_id < 0:
            continue

        cluster_id_str = "noise" if p.cluster_id < 0 else str(p.cluster_id)
        if res.get(cluster_id_str) is None:
            res[cluster_id_str] = []
        res[cluster_id_str].append((p.x, p.y))
    return res
