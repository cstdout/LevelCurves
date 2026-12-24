from matplotlib.colors import Normalize, to_hex
from matplotlib import colormaps
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from levelcurves.levelcurves import LevelCurvesDetection
from levelcurves.marchingsquares import level_curves_marching_squares
from levelcurves.gradientmethod import level_curves_gradient_method
import time
from math import *
from mainwindow.converttocallable import convert_to_callable
from pathlib import Path


def visualize(proposed_method_data, marching_squares_data, gradient_method_data, domain_data):
    x_min = domain_data['x_min']
    x_max = domain_data['x_max']

    y_min = domain_data['y_min']
    y_max = domain_data['y_max']

    z_start = domain_data['z_start']
    z_step = domain_data['z_step']
    level_count = domain_data['level_count']

    width_px, height_px = 1000, 500
    dpi = 100

    fig = plt.figure(figsize=(width_px / dpi, height_px / dpi), dpi=dpi)
    fig.suptitle(f"f(x,y) = {domain_data['proposed_func']}\n Level count: {level_count}; z_start={z_start}; z_step={z_step}", fontsize=14, fontweight='bold')
    ax1 = fig.add_subplot(1, 3, 1)

    cmap = colormaps["viridis"]
    vmin = z_start
    vmax = z_start + z_step * level_count
    norm = Normalize(vmin=vmin, vmax=vmax)

    # levels = list(np.linspace(vmin, vmax, level_count))
    i = z_start
    for layer_point_path in proposed_method_data["layers"]:
        for point_path in layer_point_path:
            rgba = cmap(norm(i))
            lc = LineCollection([point_path], color=to_hex(rgba), linewidths=1.2)
            ax1.add_collection(lc)
        i += z_step

    ax1.set_title("Level curves. DBSCAN-based approach")
    # Set limits
    ax1.set_xlim(x_min, x_max)
    ax1.set_ylim(y_min, y_max)

    # Grid
    ax1.grid(True, linestyle="--", color="lightgray")

    # X-axis with arrow
    ax1.annotate("", xy=(x_max, 0), xytext=(x_min, 0), arrowprops=dict(arrowstyle="->",
                                                                       color="black",
                                                                       linewidth=1.5))

    # Y-axis with arrow
    ax1.annotate("", xy=(0, y_max), xytext=(0, y_min), arrowprops=dict(arrowstyle="->",
                                                                       color="black",
                                                                       linewidth=1.5))

    # Axis labels
    ax1.text(x_max - 0.5, 0.4, "X", fontsize=14)
    ax1.text(0.4, y_max - 0.5, "Y", fontsize=14)

    ax1.text(0.5, -0.15, proposed_method_data["time"], transform=ax1.transAxes, ha="center", va="top", fontsize=10)

    # Ticks
    ax1.set_xticks(range(int(x_min), int(x_max) + 1))
    ax1.set_yticks(range(int(y_min), int(y_max) + 1))

    ax1.set_aspect("equal")

    ax2 = fig.add_subplot(1, 3, 2)
    i = z_start
    for (level, lines) in gradient_method_data["curves"]:
        for line in lines:
            rgba = cmap(norm(i))
            ax2.plot(line[:, 0], line[:, 1], color=to_hex(rgba), lw=1.1)

    i += z_step

    ax2.set_title("Gradient-based method")
    # Set limits
    ax2.set_xlim(x_min, x_max)
    ax2.set_ylim(y_min, y_max)

    # Grid
    ax2.grid(True, linestyle="--", color="lightgray")

    # X-axis with arrow
    ax2.annotate("", xy=(x_max, 0), xytext=(x_min, 0), arrowprops=dict(arrowstyle="->",
                                                                       color="black",
                                                                       linewidth=1.5))

    # Y-axis with arrow
    ax2.annotate("", xy=(0, y_max), xytext=(0, y_min), arrowprops=dict(arrowstyle="->",
                                                                       color="black",
                                                                       linewidth=1.5))

    # Axis labels
    ax2.text(x_max - 0.5, 0.4, "X", fontsize=14)
    ax2.text(0.4, y_max - 0.5, "Y", fontsize=14)

    ax2.text(0.5, -0.15, gradient_method_data["time"], transform=ax2.transAxes, ha="center", va="top", fontsize=10)

    # Ticks
    ax2.set_xticks(range(int(x_min), int(x_max) + 1))
    ax2.set_yticks(range(int(y_min), int(y_max) + 1))

    ax2.set_aspect("equal")

    ax3 = fig.add_subplot(1, 3, 3)
    i = z_start
    for (level, lines) in marching_squares_data["curves"]:
        for line in lines:
            rgba = cmap(norm(i))
            ax3.plot(line[:, 0], line[:, 1], color=to_hex(rgba), lw=1.1)

    i += z_step

    ax3.set_title("Marching Squares ContourPy approach")
    # Set limits
    ax3.set_xlim(x_min, x_max)
    ax3.set_ylim(y_min, y_max)

    # Grid
    ax3.grid(True, linestyle="--", color="lightgray")

    # X-axis with arrow
    ax3.annotate("", xy=(x_max, 0), xytext=(x_min, 0), arrowprops=dict(arrowstyle="->",
                                                                       color="black",
                                                                       linewidth=1.5))

    # Y-axis with arrow
    ax3.annotate("", xy=(0, y_max), xytext=(0, y_min), arrowprops=dict(arrowstyle="->",
                                                                       color="black",
                                                                       linewidth=1.5))

    # Axis labels
    ax3.text(x_max - 0.5, 0.4, "X", fontsize=14)
    ax3.text(0.4, y_max - 0.5, "Y", fontsize=14)

    ax3.text(0.5, -0.15, marching_squares_data["time"], transform=ax3.transAxes, ha="center", va="top", fontsize=10)

    # Ticks
    ax3.set_xticks(range(int(x_min), int(x_max) + 1))
    ax3.set_yticks(range(int(y_min), int(y_max) + 1))

    ax3.set_aspect("equal")

    fig.subplots_adjust(left=0.05, right=0.97, bottom=0.12, top=0.95, wspace=0.25)

    output_dir = "output_img"
    filename = f"comparison_{domain_data['test_num']}.png"

    output_path = Path.cwd().joinpath(output_dir, filename)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    plt.savefig(output_path, dpi=dpi)


if __name__ == "__main__":

    test_sets = [
        {
            "proposed_func_str": "(x*y)**3 + x * y",
            "levels": (5, 10, 20),
            "z_start": 0.5,
            "z_step": 1.5
        },
        {
            "proposed_func_str": "x**2 + y**2 + x * y",
            "levels": (5, 10, 20),
            "z_start": 0.5,
            "z_step": 1.5
        },
        {
            "proposed_func_str": "cos(x) * sin(y)",
            "levels": (5, 10, 20),
            "z_start": -1,
            "z_step": 0.1
        }
    ]

    x_min = -5
    x_max = 5
    y_min = -5
    y_max = 5
    min_radius = 0.7
    x_step = 0.1
    y_step = 0.5

    test_num = 0
    for t in test_sets:
        func_str = t["proposed_func_str"]
        z_start = t["z_start"]
        z_step = t["z_step"]
        proposed_func = convert_to_callable(func_str)
        for level in t["levels"]:
            dbscan_based_level_curves = LevelCurvesDetection()
            dbscan_based_level_curves.set_func(proposed_func)
            dbscan_based_level_curves.set_level_count(level)
            dbscan_based_level_curves.set_z_start(z_start)
            dbscan_based_level_curves.set_z_step(z_step)

            domain_data = {
                "x_min": x_min,
                "x_max": x_max,
                "y_min": y_min,
                "y_max": y_max,
                "z_start": z_start,
                "z_step": z_step,
                "level_count": level,
                "proposed_func": func_str,
                "test_num": test_num
            }
            dbscan_start = time.time()
            detected_level_curves = dbscan_based_level_curves.detect_level_curves(x_min,
                                                                                  x_max,
                                                                                  y_min,
                                                                                  y_max,
                                                                                  min_radius,
                                                                                  x_step,
                                                                                  y_step)
            dbscan_time = int((time.time() - dbscan_start) * 1000)

            marching_squares_start = time.time()
            levels, curves = level_curves_marching_squares(x_min,
                                                           x_max,
                                                           y_min,
                                                           y_max,
                                                           z_start,
                                                           z_step,
                                                           level,
                                                           proposed_func)
            marching_squares_time = int((time.time() - marching_squares_start) * 1000)

            marching_squares_data = {
                "levels": levels,
                "curves": curves,
                "time": str(marching_squares_time) + " msec"
            }
            grad_start = time.time()
            levels_gradient, curves_gradient = level_curves_gradient_method(x_min,
                                                                            x_max,
                                                                            y_min,
                                                                            y_max,
                                                                            0.1,
                                                                            z_start,
                                                                            z_step,
                                                                            level,
                                                                            proposed_func)
            grad_time = int((time.time() - grad_start) * 1000)
            gradient_method_data = {
                "levels": levels_gradient,
                "curves": curves_gradient,
                "time": str(grad_time) + " msec"
            }

            visualize({"layers": detected_level_curves, "time": str(dbscan_time) + " msec"},
                      marching_squares_data,
                      gradient_method_data,
                      domain_data)
            test_num += 1
