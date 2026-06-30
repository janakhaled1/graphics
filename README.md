# Computer Graphics Algorithms

A professional Python implementation of **7 core computer graphics algorithms** with dark-themed visualizations, an interactive GUI, a web-based canvas visualizer, step-by-step console output, and CSV exports.

---

## Algorithms Implemented

| # | Algorithm | Key Concept |
|---|-----------|-------------|
| 1 | DDA Line Drawing | Floating-point incremental rasterization |
| 2 | Bresenham Line Drawing | Integer-only decision parameter |
| 3 | Midpoint Circle | 8-way symmetry + integer arithmetic |
| 4 | Flood Fill (BFS) | 4-connectivity queue-based fill |
| 5 | Cohen-Sutherland Clipping | 4-bit outcode + iterative clipping |
| 6 | 2D Transformations | Homogeneous 3×3 matrices |
| 7 | Cubic Spline Curves | Natural spline interpolation |

---

## Project Structure

```
graphics/
├── algorithms.py      # All 7 algorithms — run this for CSV + PNG output
├── gui.py             # Tkinter interactive GUI
├── index.html         # Web-based animated canvas visualizer
├── output/            # Auto-generated on run
│   ├── dda_line.png
│   ├── dda_points.csv
│   ├── bresenham_line.png
│   ├── bresenham_points.csv
│   ├── midpoint_circle.png
│   ├── midpoint_circle_points.csv
│   ├── flood_fill.png
│   ├── flood_fill_points.csv
│   ├── cohen_sutherland.png
│   ├── cohen_sutherland_lines.csv
│   ├── transformations.png
│   ├── transformations.csv
│   ├── spline_curve.png
│   └── spline_points.csv
└── README.md
```

---

## How to Run

### Command-line (generates all PNGs + CSVs)
```bash
pip install numpy matplotlib
python algorithms.py
```

### Interactive GUI
```bash
python gui.py
```
Select any algorithm from the sidebar, hit **RUN**, and watch the console output. Click **Open Output Folder** to view the generated files.

### Web Visualizer
Open `index.html` in any browser — no server needed.
- Animated step-by-step rendering on a dark canvas
- Sidebar to switch between all 7 algorithms
- Live step info panel showing decision parameters

---

## Algorithm Details

### DDA Line Drawing
Divides dx and dy by `steps = max(|dx|, |dy|)` to get increments, then rounds at each step. Simple but uses floating-point, which can accumulate errors.

### Bresenham Line Drawing
Maintains an integer decision parameter `err`. Avoids all floating-point arithmetic — faster and exact for pixel rasterization.

### Midpoint Circle
Exploits 8-way symmetry: computes one octant then reflects to fill all 8. Decision parameter `p = 1 - r` determines whether to decrement y.

### Flood Fill
BFS (breadth-first) 4-connectivity fill. Starts from a seed pixel, expands to all neighbors with the same target color until hitting a boundary.

### Cohen-Sutherland Clipping
Each endpoint gets a 4-bit outcode (LEFT/RIGHT/BOTTOM/TOP). Lines are trivially accepted (both inside), trivially rejected (AND ≠ 0), or iteratively clipped at each boundary.

### 2D Transformations
Uses 3×3 homogeneous coordinate matrices:
- **Translation**: `[1 0 tx; 0 1 ty; 0 0 1]`
- **Rotation**: `[cosθ -sinθ 0; sinθ cosθ 0; 0 0 1]`
- **Scaling**: `[sx 0 0; 0 sy 0; 0 0 1]`

### Cubic Spline
Natural cubic spline interpolation through control points. Solves a tridiagonal system for second derivatives, with boundary condition m₀ = mₙ = 0.

---

## One-Line Summary (for vivas)

> This project implements 7 computer graphics algorithms in Python — DDA, Bresenham Line, Midpoint Circle, Flood Fill, Cohen-Sutherland Clipping, 2D Transformations, and Cubic Spline — with dark-themed plots, step-by-step console output, CSV point tables, an interactive Tkinter GUI, and a browser-based animated visualizer.
