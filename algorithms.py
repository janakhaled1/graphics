"""
Computer Graphics Algorithms
=============================
Implements 7 core computer graphics algorithms:
  1. DDA Line Drawing
  2. Bresenham Line Drawing
  3. Midpoint Circle
  4. Flood Fill
  5. Cohen-Sutherland Line Clipping
  6. 2D Transformations (Translation, Rotation, Scaling)
  7. Cubic Spline Curves

Features:
  - Dark-themed matplotlib visualizations
  - Step-by-step console output
  - CSV export of all computed points
  - Unified output folder
"""

import os
import csv
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch

# -----------------------------------------
#  Config
# -----------------------------------------
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Dark theme for all plots
plt.style.use("dark_background")
GRID_COLOR   = "#2a2a2a"
ACCENT       = "#00D4FF"
ACCENT2      = "#FF6B6B"
ACCENT3      = "#4ECDC4"
ACCENT4      = "#FFE66D"
BG           = "#0d0d0d"
POINT_COLOR  = "#00FF88"


# -----------------------------------------
#  Helpers
# -----------------------------------------

def _save_csv(filename, headers, rows):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"  [OK] CSV  → {path}")


def _save_plot(fig, filename):
    path = os.path.join(OUTPUT_DIR, filename)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=BG)
    plt.close(fig)
    print(f"  [OK] Plot → {path}")


def _base_fig(title, w=8, h=8):
    fig, ax = plt.subplots(figsize=(w, h), facecolor=BG)
    ax.set_facecolor(BG)
    ax.set_title(title, color="white", fontsize=13, fontweight="bold", pad=12)
    ax.tick_params(colors="gray")
    ax.spines[:].set_color("#333333")
    ax.grid(True, color=GRID_COLOR, linewidth=0.5, alpha=0.6)
    return fig, ax


def _print_header(title):
    print("\n" + "=" * 65)
    print(f"  ALGORITHM: {title}")
    print("=" * 65)


# -----------------------------------------
#  1. DDA Line Drawing
# -----------------------------------------

def dda_line(x1, y1, x2, y2):
    """
    Digital Differential Analyzer (DDA)
    -------------------------------------
    Computes line pixels by incrementing by dx/steps and dy/steps
    at each step, where steps = max(|dx|, |dy|).
    Simple but uses floating-point arithmetic.
    """
    _print_header("DDA Line Drawing")

    dx    = x2 - x1
    dy    = y2 - y1
    steps = max(abs(dx), abs(dy))
    x_inc = dx / steps
    y_inc = dy / steps

    x, y  = float(x1), float(y1)
    points = []

    print(f"  Start=({x1},{y1})  End=({x2},{y2})  Steps={steps}")
    print(f"  x_inc={x_inc:.4f}  y_inc={y_inc:.4f}\n")
    print(f"  {'Step':>4}  {'x':>8}  {'y':>8}  {'round(x)':>8}  {'round(y)':>8}")
    print("  " + "-" * 44)

    rows = []
    for i in range(int(steps) + 1):
        rx, ry = round(x), round(y)
        points.append((rx, ry))
        print(f"  {i:>4}  {x:>8.4f}  {y:>8.4f}  {rx:>8}  {ry:>8}")
        rows.append([i, f"{x:.4f}", f"{y:.4f}", rx, ry])
        x += x_inc
        y += y_inc

    _save_csv("dda_points.csv", ["Step", "x (float)", "y (float)", "round(x)", "round(y)"], rows)

    # Plot
    fig, ax = _base_fig("DDA Line Drawing")
    px = [p[0] for p in points]
    py = [p[1] for p in points]
    ax.scatter(px, py, color=POINT_COLOR, s=60, zorder=5, label="Plotted Pixels")
    ax.plot([x1, x2], [y1, y2], color=ACCENT, linewidth=1.5, linestyle="--",
            alpha=0.5, label="Ideal Line")
    for p in points:
        ax.add_patch(plt.Rectangle((p[0]-0.5, p[1]-0.5), 1, 1,
                                   color=POINT_COLOR, alpha=0.25))
    ax.scatter([x1, x2], [y1, y2], color=ACCENT2, s=100, zorder=6,
               label="Endpoints")
    ax.set_aspect("equal")
    ax.legend(fontsize=9, labelcolor="white")
    ax.xaxis.set_major_locator(plt.MultipleLocator(1))
    ax.yaxis.set_major_locator(plt.MultipleLocator(1))
    _save_plot(fig, "dda_line.png")

    return points


# -----------------------------------------
#  2. Bresenham Line Drawing
# -----------------------------------------

def bresenham_line(x1, y1, x2, y2):
    """
    Bresenham's Line Algorithm
    ---------------------------
    Uses only integer arithmetic. Maintains a decision parameter `p`
    to determine whether to increment y at each step.
    Faster and more accurate than DDA for rasterization.
    """
    _print_header("Bresenham Line Drawing")

    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x2 > x1 else -1
    sy = 1 if y2 > y1 else -1
    err = dx - dy

    x, y   = x1, y1
    points = []
    rows   = []

    print(f"  Start=({x1},{y1})  End=({x2},{y2})")
    print(f"  dx={dx}  dy={dy}  sx={sx}  sy={sy}\n")
    print(f"  {'Step':>4}  {'x':>6}  {'y':>6}  {'err':>8}  {'Decision'}")
    print("  " + "-" * 40)

    step = 0
    while True:
        points.append((x, y))
        e2 = 2 * err
        decision = ""
        if e2 > -dy:
            err -= dy
            x   += sx
            decision += "move x "
        if e2 < dx:
            err += dx
            y   += sy
            decision += "move y"
        print(f"  {step:>4}  {points[-1][0]:>6}  {points[-1][1]:>6}  {err:>8}  {decision.strip()}")
        rows.append([step, points[-1][0], points[-1][1], err, decision.strip()])
        step += 1
        if x == x2 and y == y2:
            points.append((x, y))
            rows.append([step, x, y, err, "end"])
            print(f"  {step:>4}  {x:>6}  {y:>6}  {err:>8}  end")
            break

    _save_csv("bresenham_points.csv",
              ["Step", "x", "y", "err", "Decision"], rows)

    fig, ax = _base_fig("Bresenham Line Drawing")
    px = [p[0] for p in points]
    py = [p[1] for p in points]
    ax.scatter(px, py, color=ACCENT, s=60, zorder=5, label="Plotted Pixels")
    ax.plot([x1, x2], [y1, y2], color=ACCENT2, linewidth=1.5,
            linestyle="--", alpha=0.5, label="Ideal Line")
    for p in points:
        ax.add_patch(plt.Rectangle((p[0]-0.5, p[1]-0.5), 1, 1,
                                   color=ACCENT, alpha=0.2))
    ax.scatter([x1, x2], [y1, y2], color=ACCENT4, s=100, zorder=6,
               label="Endpoints")
    ax.set_aspect("equal")
    ax.legend(fontsize=9, labelcolor="white")
    ax.xaxis.set_major_locator(plt.MultipleLocator(1))
    ax.yaxis.set_major_locator(plt.MultipleLocator(1))
    _save_plot(fig, "bresenham_line.png")

    return points


# -----------------------------------------
#  3. Midpoint Circle
# -----------------------------------------

def midpoint_circle(cx, cy, r):
    """
    Midpoint Circle Algorithm
    --------------------------
    Exploits 8-way symmetry to compute only 1/8 of the circle,
    then reflects to get all 8 octants. Uses integer decision
    parameter p to choose between two candidate pixels.
    """
    _print_header("Midpoint Circle Algorithm")

    x   = 0
    y   = r
    p   = 1 - r
    all_points = []
    rows       = []

    print(f"  Center=({cx},{cy})  Radius={r}")
    print(f"  Initial p = 1 - r = {p}\n")
    print(f"  {'Step':>4}  {'x':>4}  {'y':>4}  {'p':>6}  {'Decision'}")
    print("  " + "-" * 35)

    step = 0
    while x <= y:
        octants = [
            (cx+x, cy+y), (cx-x, cy+y), (cx+x, cy-y), (cx-x, cy-y),
            (cx+y, cy+x), (cx-y, cy+x), (cx+y, cy-x), (cx-y, cy-x),
        ]
        all_points.extend(octants)

        decision = "y unchanged" if p < 0 else "y decremented"
        print(f"  {step:>4}  {x:>4}  {y:>4}  {p:>6}  {decision}")
        rows.append([step, x, y, p, decision])

        if p < 0:
            p += 2 * x + 3
        else:
            y -= 1
            p += 2 * (x - y) + 5
        x += 1
        step += 1

    _save_csv("midpoint_circle_points.csv",
              ["Step", "x", "y", "p", "Decision"], rows)

    fig, ax = _base_fig("Midpoint Circle Algorithm")
    px = [p[0] for p in all_points]
    py = [p[1] for p in all_points]
    ax.scatter(px, py, color=ACCENT3, s=15, zorder=5, label="Circle Pixels")
    circle = plt.Circle((cx, cy), r, color=ACCENT2, fill=False,
                        linewidth=1, linestyle="--", alpha=0.4, label="Ideal Circle")
    ax.add_patch(circle)
    ax.scatter([cx], [cy], color=ACCENT4, s=80, zorder=6, label="Center")
    ax.set_aspect("equal")
    ax.legend(fontsize=9, labelcolor="white")
    margin = r + 3
    ax.set_xlim(cx - margin, cx + margin)
    ax.set_ylim(cy - margin, cy + margin)
    _save_plot(fig, "midpoint_circle.png")

    return all_points


# -----------------------------------------
#  4. Flood Fill
# -----------------------------------------

def flood_fill(grid_size=20, seed=(10, 10), boundary_color=1, fill_color=2):
    """
    Flood Fill Algorithm (4-connectivity, iterative BFS)
    ------------------------------------------------------
    Fills a region starting from seed until it hits boundary pixels.
    Uses a queue (BFS) to avoid recursion stack overflow.
    Grid: 0 = empty, 1 = boundary, 2 = filled.
    """
    _print_header("Flood Fill")

    # Build a grid with a rectangular boundary
    grid = np.zeros((grid_size, grid_size), dtype=int)
    # Draw boundary rectangle
    for i in range(4, 16):
        grid[4][i]  = boundary_color
        grid[15][i] = boundary_color
        grid[i][4]  = boundary_color
        grid[i][15] = boundary_color

    # BFS flood fill
    from collections import deque
    queue    = deque()
    queue.append(seed)
    filled   = []
    visited  = set()
    target   = grid[seed[1]][seed[0]]

    print(f"  Grid size: {grid_size}x{grid_size}")
    print(f"  Seed: {seed}  Boundary color: {boundary_color}  Fill color: {fill_color}")
    print(f"  Target color at seed: {target}\n")

    step = 0
    rows = []
    while queue:
        cx, cy = queue.popleft()
        if (cx, cy) in visited:
            continue
        if cx < 0 or cy < 0 or cx >= grid_size or cy >= grid_size:
            continue
        if grid[cy][cx] != target:
            continue

        grid[cy][cx] = fill_color
        visited.add((cx, cy))
        filled.append((cx, cy))
        rows.append([step, cx, cy])
        step += 1

        for nx, ny in [(cx+1,cy),(cx-1,cy),(cx,cy+1),(cx,cy-1)]:
            if (nx, ny) not in visited:
                queue.append((nx, ny))

    print(f"  Filled {len(filled)} pixels.")
    _save_csv("flood_fill_points.csv", ["Step", "x", "y"], rows)

    fig, ax = _base_fig("Flood Fill (BFS, 4-connectivity)", w=7, h=7)
    display = np.zeros((grid_size, grid_size, 3))
    for r in range(grid_size):
        for c in range(grid_size):
            v = grid[r][c]
            if v == boundary_color:
                display[r][c] = [1, 0.2, 0.2]       # red boundary
            elif v == fill_color:
                display[r][c] = [0.0, 0.83, 0.53]   # green fill
            else:
                display[r][c] = [0.05, 0.05, 0.05]  # dark empty

    ax.imshow(display, origin="lower", interpolation="nearest")
    ax.scatter([seed[0]], [seed[1]], color=ACCENT4, s=100,
               zorder=5, label=f"Seed {seed}")
    ax.set_title("Flood Fill (BFS, 4-connectivity)", color="white",
                 fontsize=13, fontweight="bold")
    ax.legend(fontsize=9, labelcolor="white")
    _save_plot(fig, "flood_fill.png")

    return grid, filled


# -----------------------------------------
#  5. Cohen-Sutherland Line Clipping
# -----------------------------------------

INSIDE = 0
LEFT   = 1
RIGHT  = 2
BOTTOM = 4
TOP    = 8

def _compute_code(x, y, x_min, y_min, x_max, y_max):
    code = INSIDE
    if x < x_min: code |= LEFT
    elif x > x_max: code |= RIGHT
    if y < y_min: code |= BOTTOM
    elif y > y_max: code |= TOP
    return code


def cohen_sutherland(lines, x_min, y_min, x_max, y_max):
    """
    Cohen-Sutherland Line Clipping
    --------------------------------
    Assigns 4-bit outcodes to each endpoint. Lines are trivially
    accepted (both INSIDE), trivially rejected (AND != 0), or
    clipped at window boundaries iteratively.
    """
    _print_header("Cohen-Sutherland Line Clipping")
    print(f"  Clip window: ({x_min},{y_min}) → ({x_max},{y_max})\n")

    results = []
    rows    = []

    for idx, (x1, y1, x2, y2) in enumerate(lines):
        c1  = _compute_code(x1, y1, x_min, y_min, x_max, y_max)
        c2  = _compute_code(x2, y2, x_min, y_min, x_max, y_max)
        ox1, oy1, ox2, oy2 = x1, y1, x2, y2
        accepted = False

        print(f"  Line {idx+1}: ({x1},{y1})→({x2},{y2})  codes={c1:04b},{c2:04b}")

        while True:
            if not (c1 | c2):       # both inside
                accepted = True
                break
            elif c1 & c2:           # both outside same region
                break
            else:
                code = c1 if c1 else c2
                if code & TOP:
                    x = x1 + (x2-x1)*(y_max-y1)/(y2-y1)
                    y = y_max
                elif code & BOTTOM:
                    x = x1 + (x2-x1)*(y_min-y1)/(y2-y1)
                    y = y_min
                elif code & RIGHT:
                    y = y1 + (y2-y1)*(x_max-x1)/(x2-x1)
                    x = x_max
                else:
                    y = y1 + (y2-y1)*(x_min-x1)/(x2-x1)
                    x = x_min

                if code == c1:
                    x1, y1 = x, y
                    c1 = _compute_code(x1, y1, x_min, y_min, x_max, y_max)
                else:
                    x2, y2 = x, y
                    c2 = _compute_code(x2, y2, x_min, y_min, x_max, y_max)

        status = "ACCEPTED" if accepted else "REJECTED"
        print(f"    → {status}  clipped: ({x1:.2f},{y1:.2f})→({x2:.2f},{y2:.2f})")
        results.append((ox1,oy1,ox2,oy2, x1,y1,x2,y2, accepted))
        rows.append([idx+1, ox1,oy1,ox2,oy2,
                     f"{x1:.2f}",f"{y1:.2f}",f"{x2:.2f}",f"{y2:.2f}", status])

    _save_csv("cohen_sutherland_lines.csv",
              ["Line","x1","y1","x2","y2",
               "Clipped x1","Clipped y1","Clipped x2","Clipped y2","Status"], rows)

    fig, ax = _base_fig("Cohen-Sutherland Line Clipping", w=9, h=8)
    rect = patches.Rectangle((x_min,y_min), x_max-x_min, y_max-y_min,
                              linewidth=2, edgecolor=ACCENT4,
                              facecolor="none", label="Clip Window")
    ax.add_patch(rect)

    for (ox1,oy1,ox2,oy2, cx1,cy1,cx2,cy2, accepted) in results:
        ax.plot([ox1,ox2],[oy1,oy2], color="#555555",
                linewidth=1, linestyle="--", alpha=0.5)
        if accepted:
            ax.plot([cx1,cx2],[cy1,cy2], color=ACCENT3,
                    linewidth=2.5, label="Clipped (visible)")

    ax.legend(fontsize=9, labelcolor="white")
    ax.set_xlim(x_min - 20, x_max + 20)
    ax.set_ylim(y_min - 20, y_max + 20)
    _save_plot(fig, "cohen_sutherland.png")

    return results


# -----------------------------------------
#  6. 2D Transformations
# -----------------------------------------

def transform_2d(polygon):
    """
    2D Transformations using homogeneous coordinates (3x3 matrices).
    -----------------------------------------------------------------
    Translation:  [1 0 tx]   Rotation:  [cosθ -sinθ 0]   Scale: [sx 0  0]
                  [0 1 ty]              [sinθ  cosθ 0]          [0  sy 0]
                  [0 0  1]              [0     0    1]          [0  0  1]
    """
    _print_header("2D Transformations")

    pts = np.array([[p[0], p[1], 1] for p in polygon], dtype=float).T  # 3xN

    tx, ty    = 30, 20
    angle_deg = 45
    sx, sy    = 1.5, 1.5
    theta     = math.radians(angle_deg)

    T_translate = np.array([[1,0,tx],[0,1,ty],[0,0,1]], dtype=float)
    T_rotate    = np.array([[math.cos(theta),-math.sin(theta),0],
                            [math.sin(theta), math.cos(theta),0],
                            [0,0,1]], dtype=float)
    T_scale     = np.array([[sx,0,0],[0,sy,0],[0,0,1]], dtype=float)

    translated = (T_translate @ pts).T
    rotated    = (T_rotate    @ pts).T
    scaled     = (T_scale     @ pts).T

    orig_pts   = pts.T

    print(f"  Original polygon: {polygon}")
    print(f"  Translation: tx={tx}, ty={ty}")
    print(f"  Rotation: {angle_deg}°")
    print(f"  Scaling: sx={sx}, sy={sy}\n")
    print(f"  {'Point':>5}  {'Orig':>12}  {'Translated':>14}  {'Rotated':>14}  {'Scaled':>14}")
    print("  " + "-" * 62)

    rows = []
    for i in range(len(polygon)):
        o  = orig_pts[i]
        tr = translated[i]
        ro = rotated[i]
        sc = scaled[i]
        print(f"  P{i+1:>3}  ({o[0]:5.1f},{o[1]:5.1f})  "
              f"({tr[0]:6.1f},{tr[1]:6.1f})  "
              f"({ro[0]:6.1f},{ro[1]:6.1f})  "
              f"({sc[0]:6.1f},{sc[1]:6.1f})")
        rows.append([i+1,
                     round(o[0],2),round(o[1],2),
                     round(tr[0],2),round(tr[1],2),
                     round(ro[0],2),round(ro[1],2),
                     round(sc[0],2),round(sc[1],2)])

    _save_csv("transformations.csv",
              ["Point","Orig X","Orig Y",
               "Trans X","Trans Y","Rot X","Rot Y","Scale X","Scale Y"], rows)

    def _poly(pts_homog, ax, color, label, lw=2):
        xs = list(pts_homog[:,0]) + [pts_homog[0,0]]
        ys = list(pts_homog[:,1]) + [pts_homog[0,1]]
        ax.plot(xs, ys, color=color, linewidth=lw, label=label)
        ax.scatter(pts_homog[:,0], pts_homog[:,1], color=color, s=40, zorder=5)

    fig, axes = plt.subplots(1, 3, figsize=(15, 5), facecolor=BG)
    titles = ["Translation", "Rotation (45°)", "Scaling (1.5x)"]
    transforms = [translated, rotated, scaled]
    colors = [ACCENT, ACCENT3, ACCENT4]

    for ax, title, tr, col in zip(axes, titles, transforms, colors):
        ax.set_facecolor(BG)
        ax.set_title(title, color="white", fontsize=11, fontweight="bold")
        ax.tick_params(colors="gray")
        ax.spines[:].set_color("#333333")
        ax.grid(True, color=GRID_COLOR, linewidth=0.5, alpha=0.6)
        _poly(orig_pts, ax, "#555555", "Original", lw=1)
        _poly(tr, ax, col, title)
        ax.legend(fontsize=8, labelcolor="white")
        ax.set_aspect("equal")

    _save_plot(fig, "transformations.png")

    return translated, rotated, scaled


# -----------------------------------------
#  7. Cubic Spline Curves
# -----------------------------------------

def cubic_spline(control_points):
    """
    Cubic Spline Interpolation
    ---------------------------
    Fits a smooth piecewise cubic polynomial through control points.
    Uses numpy's linear algebra to solve for the second derivatives
    (natural spline: second derivative = 0 at endpoints).
    """
    _print_header("Cubic Spline Curves")

    pts = np.array(control_points)
    n   = len(pts)
    t   = np.linspace(0, 1, n)

    print(f"  Control points ({n}): {control_points}\n")

    # Solve for each axis independently
    def _natural_spline(t, vals):
        n    = len(t)
        h    = np.diff(t)
        rhs  = np.zeros(n)
        for i in range(1, n-1):
            rhs[i] = 3*((vals[i+1]-vals[i])/h[i] - (vals[i]-vals[i-1])/h[i-1])
        A = np.zeros((n, n))
        A[0,0] = A[-1,-1] = 1
        for i in range(1, n-1):
            A[i,i-1] = h[i-1]
            A[i,i]   = 2*(h[i-1]+h[i])
            A[i,i+1] = h[i]
        m = np.linalg.solve(A, rhs)
        return m

    mx = _natural_spline(t, pts[:,0])
    my = _natural_spline(t, pts[:,1])

    # Evaluate spline
    t_fine = np.linspace(0, 1, 500)
    xs, ys = [], []
    rows   = []

    for tf in t_fine:
        idx = min(np.searchsorted(t, tf, side="right") - 1, n-2)
        h   = t[idx+1] - t[idx]
        a   = (t[idx+1] - tf) / h
        b   = (tf - t[idx]) / h
        xv  = (a*pts[idx,0] + b*pts[idx+1,0] +
               ((a**3-a)*mx[idx] + (b**3-b)*mx[idx+1])*(h**2)/6)
        yv  = (a*pts[idx,1] + b*pts[idx+1,1] +
               ((a**3-a)*my[idx] + (b**3-b)*my[idx+1])*(h**2)/6)
        xs.append(xv)
        ys.append(yv)
        rows.append([f"{tf:.4f}", f"{xv:.4f}", f"{yv:.4f}"])

    _save_csv("spline_points.csv", ["t", "x", "y"], rows)

    fig, ax = _base_fig("Cubic Spline Curve", w=9, h=7)
    ax.plot(xs, ys, color=ACCENT, linewidth=2.5, label="Spline Curve")
    ax.scatter(pts[:,0], pts[:,1], color=ACCENT2, s=80, zorder=6,
               label="Control Points")
    ax.plot(pts[:,0], pts[:,1], color="#555555", linewidth=1,
            linestyle="--", alpha=0.5, label="Control Polygon")
    for i, (px, py) in enumerate(control_points):
        ax.annotate(f"P{i}", (px, py), textcoords="offset points",
                    xytext=(8,6), color="white", fontsize=9)
    ax.legend(fontsize=9, labelcolor="white")
    _save_plot(fig, "spline_curve.png")

    return list(zip(xs, ys))


# -----------------------------------------
#  MAIN
# -----------------------------------------

def main():
    print("\n" + "#"*65)
    print("  COMPUTER GRAPHICS ALGORITHMS")
    print("#"*65)

    # 1. DDA Line
    dda_line(2, 3, 12, 9)

    # 2. Bresenham Line
    bresenham_line(2, 2, 14, 8)

    # 3. Midpoint Circle
    midpoint_circle(cx=0, cy=0, r=10)

    # 4. Flood Fill
    flood_fill(grid_size=20, seed=(9, 9))

    # 5. Cohen-Sutherland Clipping
    lines = [
        (10,  10,  90,  90),   # crosses window
        (-10, 50,  60,  50),   # partially inside
        (110, 110, 150, 150),  # completely outside
        (20,  5,   20,  95),   # vertical, crosses top/bottom
    ]
    cohen_sutherland(lines, x_min=20, y_min=20, x_max=80, y_max=80)

    # 6. 2D Transformations
    polygon = [(50,20),(80,20),(80,60),(65,80),(50,60)]
    transform_2d(polygon)

    # 7. Cubic Spline
    control_pts = [(10,30),(25,80),(50,60),(75,90),(90,40),(110,70),(130,30)]
    cubic_spline(control_pts)

    print("\n" + "="*65)
    print("  [OK] All algorithms complete.")
    print(f"  [OK] Outputs saved to: {OUTPUT_DIR}")
    print("="*65 + "\n")


if __name__ == "__main__":
    main()
