"""Level curves of f(x, y) traced with the gradient method.

A level curve f(x, y) = c is followed by walking along the tangent, which is
perpendicular to the gradient, t = (-f_y, f_x) / |grad f|, and then pulling the
point back onto the curve with Newton steps along the gradient:
    p <- p - (f(p) - c) * grad f / |grad f|^2

"""

import numpy as np
import matplotlib.pyplot as plt

# LEVELS = 20      # number of level curves
GRID = 200       # coarse grid used only to find the levels and starting points
STEP = 0.5       # step length, in grid cells
MAX_STEPS = 100000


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


def gradient(f, x, y, step_size):
    """Central-difference gradient of f at (x, y)."""
    return ((f(x + step_size, y) - f(x - step_size, y)) / (2 * step_size),
            (f(x, y + step_size) - f(x, y - step_size)) / (2 * step_size))


def project(f, p, c, step_size, iters=3):
    """Newton projection of p onto the level set f = c, moving along the gradient."""
    x, y = p
    for _ in range(iters):
        gx, gy = gradient(f, x, y, step_size)
        g2 = gx * gx + gy * gy
        if g2 < 1e-24:
            break
        d = (f(x, y) - c) / g2
        x, y = x - d * gx, y - d * gy
    return x, y


def trace(f, start, c, sign, box, h, step_size):
    """Walk from `start` along the level curve in direction `sign` (+1/-1).

    Returns (points, closed). Stops at the domain boundary, at a critical point,
    or when the curve returns to its starting point (closed curve).
    """
    xmin, xmax, ymin, ymax = box
    pts = []
    x, y = start
    for step in range(MAX_STEPS):
        gx, gy = gradient(f, x, y, step_size)
        norm = np.hypot(gx, gy)
        # critical point: no tangent
        if norm < 1e-9:
            return pts, False

        # predictor: step along the tangent;
        # corrector: Newton projection
        nx, ny = x + sign * h * (-gy) / norm, y + sign * h * gx / norm
        nx, ny = project(f, (nx, ny), c, step_size)
        if not (xmin <= nx <= xmax and ymin <= ny <= ymax):
            # leaving the domain: cut the step at the boundary
            s = 1.0
            if nx > xmax:
                s = min(s, (xmax - x) / (nx - x))
            if nx < xmin:
                s = min(s, (xmin - x) / (nx - x))
            if ny > ymax:
                s = min(s, (ymax - y) / (ny - y))
            if ny < ymin:
                s = min(s, (ymin - y) / (ny - y))
            pts.append((x + s * (nx - x), y + s * (ny - y)))
            return pts, False

        if step > 5 and np.hypot(nx - start[0], ny - start[1]) < h:
            # back at the start: closed curve
            pts.append(start)
            return pts, True
        pts.append((nx, ny))
        x, y = nx, ny
    return pts, False


def level_curves(f, z, xs, ys, c, h, step_size):
    """All curves of level c: seeds come from sign changes of z - c on the grid edges."""
    box = (xs[0], xs[-1], ys[0], ys[-1])
    dx, dy = xs[1] - xs[0], ys[1] - ys[0]
    d = z - c
    
    # starting points for tracing the level curves
    seeds = []
    # horizontal edges
    for i, j in zip(*np.nonzero(d[:, :-1] * d[:, 1:] < 0)):
        t = d[i, j] / (d[i, j] - d[i, j + 1])
        seeds.append((xs[j] + t * dx, ys[i]))
    # vertical edges
    for i, j in zip(*np.nonzero(d[:-1, :] * d[1:, :] < 0)):
        t = d[i, j] / (d[i, j] - d[i + 1, j])
        seeds.append((xs[j], ys[i] + t * dy))

    # cells already crossed
    visited = np.zeros((len(ys), len(xs)), dtype=bool)
    cell = lambda p: (min(int((p[1] - ys[0]) / dy), len(ys) - 1),
                      min(int((p[0] - xs[0]) / dx), len(xs) - 1))
    curves = []
    for seed in seeds:
        if visited[cell(seed)]:
            continue
        p0 = project(f, seed, c, step_size)
        fwd, closed = trace(f, p0, c, 1, box, h, step_size)
        if closed:
            pts = [p0] + fwd
        else:
            back, _ = trace(f, p0, c, -1, box, h, step_size)
            pts = back[::-1] + [p0] + fwd
        for p in pts:
            visited[cell(p)] = True
        if len(pts) > 1:
            curves.append(np.array(pts))
    return curves


def level_curves_gradient_method(x_min, x_max, y_min, y_max, step_size, z_start, z_step, level_count, func):
    xs = np.linspace(x_min, x_max, GRID)
    ys = np.linspace(y_min, y_max, GRID)
    X, Y = np.meshgrid(xs, ys)
    z = np.vectorize(func, otypes=[float])(X, Y)

    h = STEP * min(xs[1] - xs[0], ys[1] - ys[0])
    # step_size = 1e-6 * max(a.xmax - a.xmin, a.ymax - a.ymin)

    # 1. calculate all level curves
    # levels = compute_levels(z, LEVELS)
    z_end = z_start + level_count * z_step
    levels = compute_levels(z, z_start, z_end, z_step)
    curves = [(c, level_curves(func, z, xs, ys, c, h, step_size)) for c in levels]
    return levels, curves


def draw_level_curves_obtained_from_gradient_method(levels, curves, x_min, x_max, y_min, y_max):
    # 2. only then draw them
    fig, ax = plt.subplots(figsize=(6, 6))
    colors = plt.cm.viridis(np.linspace(0, 1, len(levels)))
    for (c, lines), color in zip(curves, colors):
        for line in lines:
            ax.plot(line[:, 0], line[:, 1], color=color, lw=1.1)
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    ax.set_aspect("equal")
    ax.set_title("Level Curves. Gradient method")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    plt.show()


if __name__ == "__main__":
    def my_func(x,y):
        return x**2 + y**2 + x * y
    levels, curves = level_curves_gradient_method(-5, 5, -5, 5, 0.1, 0.0, 1.5, 10, my_func)
    draw_level_curves_obtained_from_gradient_method(levels, curves, -5, 5, -5, 5)