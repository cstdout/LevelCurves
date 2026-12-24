import math
import os

import numpy as np
import matplotlib.pyplot as plt
from contourpy import LineType, contour_generator
import time


RESOLUTION = 800

# 0 to use all available CPU cores
THREADS = 0


def make_generator(x, y, z, threads, chunk_size=None):
    if threads == 1:
        return contour_generator(x, y, z, name="serial", line_type=LineType.Separate)
    if chunk_size is None:
        workers = threads or os.cpu_count() or 1
        per_axis = max(2, math.ceil(math.sqrt(workers * 4)))
        chunk_size = max(16, math.ceil(max(z.shape) / per_axis))
    print("Worker count for marching squares: ", workers)
    return contour_generator(x, y, z, name="threaded", line_type=LineType.Separate,
                             chunk_size=chunk_size, thread_count=threads)


# def compute_levels(z, n):
#     zf = z[np.isfinite(z)]
#     return np.linspace(zf.min(), zf.max(), n + 2)[1:-1]


def compute_levels(z, z_start=None, z_end=None, z_step=None, n=20):
    zf = z[np.isfinite(z)]
    if z_start is None:
        z_start = zf.min()
    if z_end is None:
        z_end = zf.max()
    if z_end < z_start:
        raise ValueError("z_end must be >= z_start")

    if z_step is None:
        z_step = (z_end - z_start) / (n + 1)
        return z_start + z_step * np.arange(1, n + 1)   # same as before

    if z_step <= 0:
        raise ValueError("z_step must be positive")
    count = int(np.floor((z_end - z_start) / z_step + 1e-9)) + 1
    return z_start + z_step * np.arange(count)


def level_curves_marching_squares(x_min, x_max, y_min, y_max, z_start, z_step, level_count, func):
    x = np.linspace(x_min, x_max, RESOLUTION)
    y = np.linspace(y_min, y_max, RESOLUTION)
    X, Y = np.meshgrid(x, y)
    z = np.vectorize(func, otypes=[float])(X, Y)

    # 1. calculate all level curves
    z_end = z_start + level_count * z_step
    levels = compute_levels(z, z_start, z_end, z_step)
    gen = make_generator(x, y, z, THREADS)

    curves = [(level, gen.lines(level)) for level in levels]
    return levels, curves


def draw_level_curves_obtained_from_marching_squares_method(levels, curves):
    fig, ax = plt.subplots(figsize=(6, 6))
    colors = plt.cm.viridis(np.linspace(0, 1, len(levels)))
    for (level, lines), color in zip(curves, colors):
        for line in lines:
            ax.plot(line[:, 0], line[:, 1], color=color, lw=1.1)
    ax.set_aspect("equal")
    ax.set_title("Level Curves. Marching Squares")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    plt.show()


def main(x_min, x_max, y_min, y_max, z_start, z_step, level_count, func):
    start = time.time()
    levels, curves = level_curves_marching_squares(x_min, x_max, y_min, y_max, z_start, z_step, level_count, func)
    print(int((time.time() - start) * 1000))
    draw_level_curves_obtained_from_marching_squares_method(levels, curves)


if __name__ == "__main__":
    def my_func(x,y):
        return x**2 + y**2 + x * y
    main(-5, 5, -5, 5, 0.0, 1.5, 10, my_func)