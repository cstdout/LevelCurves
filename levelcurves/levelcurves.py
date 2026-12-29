from .point import Point, distance
from .dbscan import dbscan


class LevelCurvesDetection:
    def __init__(self, func=None, accuracy=1e-6):
        self.func = func
        self.EPS = accuracy
        self.level_count = 1
        self.z_start = 0.0
        self.z_step = 0.1

    def set_func(self, func):
        self.func = func

    def set_accuracy(self, accuracy):
        self.EPS = accuracy

    def set_level_count(self, level_count):
        self.level_count = level_count

    def set_z_start(self, z_start):
        self.z_start = z_start

    def set_z_step(self, z_step):
        self.z_step = z_step

    def function_at_level(self, x=0.0, y=0.0, z0=0.0):
        return self.func(x, y) - z0

    def get_intervals_where_function_changes_its_sign(self,
                                                      x0,
                                                      y_min,
                                                      y_max,
                                                      y_step,
                                                      z0):
        intervals = []
        y0 = y_min
        current_val = self.function_at_level(x0, y0, z0)
        prev_val = current_val

        y0 += y_step
        while y0 < y_max:
            current_val = self.function_at_level(x0, y0, z0)
            is_positive = (current_val > 0 and prev_val > 0)
            is_negative = (current_val < 0 and prev_val < 0)
            is_root = (abs(current_val) <= self.EPS)
            if is_root or not (is_positive or is_negative):
                intervals.append((y0 - y_step, y0, current_val > prev_val))

            prev_val = current_val
            y0 += y_step
        return intervals

    def solver(self, x0, z0, y_min, y_max, is_increasing=False):
        L = y_min
        R = y_max
        mid = 0
        while abs(L - R) > self.EPS:
            mid = (L + (R - L) * 0.5)
            val = self.function_at_level(x0, mid, z0)
            if is_increasing and val < 0 or not is_increasing and val > 0:
                L = mid
            else:
                R = mid
        return mid

    def find_intersection_points(self,
                                 x_min,
                                 x_max,
                                 y_min,
                                 y_max,
                                 z0,
                                 x_step=0.1,
                                 y_step=0.5):
        intersection_points = []
        x0 = x_min

        change_sign_intervals = []
        while x0 < x_max:
            change_sign_intervals = self.get_intervals_where_function_changes_its_sign(x0, y_min, y_max, y_step, z0)
            for interval in change_sign_intervals:
                y = self.solver(x0, z0, interval[0], interval[1], interval[2])
                if abs(self.function_at_level(x0, y, z0)) <= self.EPS:
                    intersection_points.append((x0, y))
            x0 += x_step

            change_sign_intervals.clear()

        return intersection_points

    @staticmethod
    def get_idx_of_closest_neighbour(cluster_points,
                                     point,
                                     start_idx=0,
                                     reverse=False):
        i = start_idx
        point_count = len(cluster_points)
        min_distance = distance(cluster_points[i], point)
        closest_point_index = i
        if not reverse:
            i += 1
            while i < point_count:
                current_distance = distance(cluster_points[i], point)
                if current_distance < min_distance:
                    min_distance = current_distance
                    closest_point_index = i
                i += 1

        else:
            i -= 1
            while i >= 0:
                current_distance = distance(cluster_points[i], point)
                if current_distance < min_distance:
                    min_distance = current_distance
                    closest_point_index = i
                i -= 1

        return closest_point_index

    @staticmethod
    def connect_point_clusters(cluster_points, min_radius):
        point_count = len(cluster_points)
        visited_points = [0] * point_count
        point_path = []
        i = 0
        idx_of_last_visited_point = 0
        while i < point_count:
            if i == 0:
                idx_of_last_visited_point = i
                point_path.append(cluster_points[idx_of_last_visited_point])
                visited_points[idx_of_last_visited_point] = 1
            else:
                p = cluster_points[idx_of_last_visited_point]
                idx_of_last_visited_point = LevelCurvesDetection.get_idx_of_closest_neighbour(cluster_points,
                                                                                              p,
                                                                                              i)
                visited_points[idx_of_last_visited_point] = 1
                point_path.append(cluster_points[idx_of_last_visited_point])
            i += 1

        i = idx_of_last_visited_point
        while i >= 0:
            if visited_points[i] == 0:
                p = cluster_points[idx_of_last_visited_point]
                idx_of_last_visited_point = LevelCurvesDetection.get_idx_of_closest_neighbour(cluster_points,
                                                                                              p,
                                                                                              i,
                                                                                              True)
                visited_points[idx_of_last_visited_point] = 1
                point_path.append(cluster_points[idx_of_last_visited_point])
            i -= 1

        if distance(cluster_points[idx_of_last_visited_point], cluster_points[0]) <= min_radius:
            point_path.append(cluster_points[0])

        visited_points.clear()
        return point_path

    def detect_level_curves(self,
                            x_min,
                            x_max,
                            y_min,
                            y_max,
                            min_radius,
                            x_step,
                            y_step):
        layers = []
        z0 = self.z_start
        i = 0
        while i < self.level_count:
            point_paths = []
            points = self.find_intersection_points(x_min, x_max, y_min, y_max, z0, x_step, y_step)

            # convert from tuple to Point
            pts = []
            for p in points:
                pts.append(Point(p[0], p[1]))

            clustered_points = dbscan(pts, min_radius)
            for key in clustered_points.keys():
                point_path = LevelCurvesDetection.connect_point_clusters(clustered_points[key], min_radius)
                point_paths.append(point_path)
            layers.append(point_paths)

            z0 += self.z_step
            i += 1
            points.clear()

        return layers

