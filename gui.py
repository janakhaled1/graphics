"""
Computer Graphics Interactive GUI
===================================
Tkinter-based interface to run and visualize all 7 graphics algorithms.
Run: python gui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import sys
import os
import threading

ALGORITHMS = [
    "DDA Line Drawing",
    "Bresenham Line Drawing",
    "Midpoint Circle",
    "Flood Fill",
    "Cohen-Sutherland Clipping",
    "2D Transformations",
    "Cubic Spline Curves",
    "Run ALL Algorithms",
]

BG_DARK   = "#0d0d0d"
BG_CARD   = "#1a1a2e"
BG_PANEL  = "#16213e"
ACCENT    = "#00D4FF"
ACCENT2   = "#FF6B6B"
ACCENT3   = "#4ECDC4"
TEXT      = "#e0e0e0"
TEXT_DIM  = "#888888"
FONT_MAIN = ("Consolas", 11)
FONT_HEAD = ("Consolas", 13, "bold")
FONT_MONO = ("Consolas", 10)


class GraphicsGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Computer Graphics Algorithms — Interactive Viewer")
        self.root.configure(bg=BG_DARK)
        self.root.geometry("950x650")
        self.root.resizable(True, True)

        self._build_ui()

    # ── UI Layout ─────────────────────────────────────────────────────────

    def _build_ui(self):
        # Title bar
        title_bar = tk.Frame(self.root, bg=BG_PANEL, pady=10)
        title_bar.pack(fill="x")
        tk.Label(title_bar, text="⬡  Computer Graphics Algorithms",
                 font=("Consolas", 15, "bold"),
                 fg=ACCENT, bg=BG_PANEL).pack(side="left", padx=20)
        tk.Label(title_bar, text="Dark-theme visualizer  |  Python + Matplotlib",
                 font=FONT_MONO, fg=TEXT_DIM, bg=BG_PANEL).pack(side="right", padx=20)

        # Main pane
        main = tk.Frame(self.root, bg=BG_DARK)
        main.pack(fill="both", expand=True, padx=15, pady=10)

        # Left panel — algorithm list
        left = tk.Frame(main, bg=BG_CARD, width=260, bd=0)
        left.pack(side="left", fill="y", padx=(0,10))
        left.pack_propagate(False)

        tk.Label(left, text="SELECT ALGORITHM", font=("Consolas", 9, "bold"),
                 fg=TEXT_DIM, bg=BG_CARD).pack(anchor="w", padx=12, pady=(14,6))

        self.algo_var = tk.StringVar(value=ALGORITHMS[0])
        for algo in ALGORITHMS:
            color   = ACCENT if algo == "Run ALL Algorithms" else TEXT
            btn = tk.Radiobutton(
                left, text=algo, variable=self.algo_var, value=algo,
                font=FONT_MAIN, fg=color, bg=BG_CARD,
                selectcolor=BG_PANEL, activebackground=BG_CARD,
                activeforeground=ACCENT, anchor="w", padx=10,
                indicatoron=False, relief="flat",
                command=self._on_select
            )
            btn.pack(fill="x", padx=8, pady=2)

        # Separator
        tk.Frame(left, bg="#333", height=1).pack(fill="x", padx=12, pady=10)

        # Run button
        self.run_btn = tk.Button(
            left, text="▶  RUN", font=("Consolas", 12, "bold"),
            fg=BG_DARK, bg=ACCENT, activebackground=ACCENT3,
            relief="flat", cursor="hand2", pady=8,
            command=self._run
        )
        self.run_btn.pack(fill="x", padx=12, pady=4)

        # Open output folder
        tk.Button(
            left, text="📁  Open Output Folder",
            font=FONT_MONO, fg=TEXT_DIM, bg=BG_CARD,
            activebackground=BG_PANEL, relief="flat",
            cursor="hand2", command=self._open_output
        ).pack(fill="x", padx=12, pady=2)

        # Right panel — console output
        right = tk.Frame(main, bg=BG_DARK)
        right.pack(side="left", fill="both", expand=True)

        tk.Label(right, text="CONSOLE OUTPUT", font=("Consolas", 9, "bold"),
                 fg=TEXT_DIM, bg=BG_DARK).pack(anchor="w", pady=(0,4))

        self.console = scrolledtext.ScrolledText(
            right, font=FONT_MONO, bg="#050510", fg=TEXT,
            insertbackground=ACCENT, relief="flat",
            state="disabled", wrap="word"
        )
        self.console.pack(fill="both", expand=True)
        self.console.tag_config("accent",  foreground=ACCENT)
        self.console.tag_config("success", foreground=ACCENT3)
        self.console.tag_config("error",   foreground=ACCENT2)
        self.console.tag_config("dim",     foreground=TEXT_DIM)

        # Status bar
        self.status_var = tk.StringVar(value="Ready.")
        status_bar = tk.Label(
            self.root, textvariable=self.status_var,
            font=FONT_MONO, fg=TEXT_DIM, bg=BG_PANEL,
            anchor="w", padx=15, pady=5
        )
        status_bar.pack(fill="x", side="bottom")

        self._log("Welcome to the Computer Graphics Algorithms Viewer.\n", "dim")
        self._log("Select an algorithm on the left and press RUN.\n", "dim")
        self._log("Output PNGs and CSVs will be saved to the output/ folder.\n\n", "dim")

    # ── Logic ──────────────────────────────────────────────────────────────

    def _on_select(self):
        algo = self.algo_var.get()
        self._log(f"\n→ Selected: {algo}\n", "accent")

    def _log(self, text, tag=None):
        self.console.config(state="normal")
        if tag:
            self.console.insert("end", text, tag)
        else:
            self.console.insert("end", text)
        self.console.see("end")
        self.console.config(state="disabled")

    def _clear(self):
        self.console.config(state="normal")
        self.console.delete("1.0", "end")
        self.console.config(state="disabled")

    def _run(self):
        self._clear()
        algo = self.algo_var.get()
        self._log(f"Running: {algo}\n", "accent")
        self._log("─" * 60 + "\n", "dim")
        self.status_var.set(f"Running {algo}...")
        self.run_btn.config(state="disabled", text="Running...")
        threading.Thread(target=self._execute, args=(algo,), daemon=True).start()

    def _execute(self, algo):
        script = os.path.join(os.path.dirname(__file__), "algorithms.py")

        # Build a small Python snippet that calls the right function
        algo_map = {
            "DDA Line Drawing":           "dda_line(2, 3, 12, 9)",
            "Bresenham Line Drawing":     "bresenham_line(2, 2, 14, 8)",
            "Midpoint Circle":            "midpoint_circle(0, 0, 10)",
            "Flood Fill":                 "flood_fill(20, (9,9))",
            "Cohen-Sutherland Clipping":  (
                "cohen_sutherland([(10,10,90,90),(-10,50,60,50),"
                "(110,110,150,150),(20,5,20,95)],20,20,80,80)"
            ),
            "2D Transformations":         (
                "transform_2d([(50,20),(80,20),(80,60),(65,80),(50,60)])"
            ),
            "Cubic Spline Curves":        (
                "cubic_spline([(10,30),(25,80),(50,60),(75,90),(90,40),(110,70),(130,30)])"
            ),
            "Run ALL Algorithms":         "main()",
        }

        call = algo_map.get(algo, "main()")
        code = (
            f"import sys; sys.path.insert(0, r'{os.path.dirname(script)}');"
            f"from algorithms import *; {call}"
        )

        try:
            result = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True, text=True, timeout=60,
                encoding="utf-8", errors="replace",
                env={**os.environ, "PYTHONIOENCODING": "utf-8"}
            )
            out = result.stdout
            err = result.stderr

            if out:
                self.root.after(0, self._log, out)
            if err:
                self.root.after(0, self._log, "\n[STDERR]\n" + err, "error")

            if result.returncode == 0:
                self.root.after(0, self._log,
                                "\n✓ Done! Check the output/ folder for PNGs and CSVs.\n",
                                "success")
                self.root.after(0, self.status_var.set, "✓ Completed successfully.")
            else:
                self.root.after(0, self.status_var.set, "✗ Error — see console.")

        except subprocess.TimeoutExpired:
            self.root.after(0, self._log, "\n✗ Timed out.\n", "error")
            self.root.after(0, self.status_var.set, "✗ Timed out.")
        except Exception as e:
            self.root.after(0, self._log, f"\n✗ Exception: {e}\n", "error")
            self.root.after(0, self.status_var.set, "✗ Error.")
        finally:
            self.root.after(0, self.run_btn.config,
                            {"state": "normal", "text": "▶  RUN"})

    def _open_output(self):
        out = os.path.join(os.path.dirname(__file__), "output")
        os.makedirs(out, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(out)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", out])
        else:
            subprocess.Popen(["xdg-open", out])


# ── Entry point ────────────────────────────────────────────────────────────

def main():
    root = tk.Tk()
    app  = GraphicsGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
