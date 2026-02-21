"""
Human-like mouse movement via quadratic Bézier curves + ease-out easing.

For large movements: a slight perpendicular curve is added to the path so
  the mouse doesn't travel in a perfectly straight line (more natural).
For small close-range adjustments: direct pixel nudge (keep it tight).
"""

from ctypes import windll
import math
import random
import numpy as np


# ---------------------------------------------------------------------------
# Easing
# ---------------------------------------------------------------------------

def _ease_out_cubic(t: float) -> float:
    return 1.0 - (1.0 - t) ** 3


# ---------------------------------------------------------------------------
# Bézier
# ---------------------------------------------------------------------------

def _quad_bezier(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, t: float) -> np.ndarray:
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2


def _mouse_rel(dx: int, dy: int):
    windll.user32.mouse_event(0x0001, dx, dy, 0, 0)


def bezier_move(dx: float, dy: float, steps: int = 4):
    """
    Move the mouse by (dx, dy) along a slightly curved Bézier path.
    The perpendicular offset of the control point adds a natural arc,
    randomised per call so every movement looks slightly different.
    """
    if steps <= 1 or (abs(dx) < 2 and abs(dy) < 2):
        _mouse_rel(int(round(dx)), int(round(dy)))
        return

    length = math.hypot(dx, dy)
    if length > 0:
        # Perpendicular unit vector
        px, py = -dy / length, dx / length
    else:
        px, py = 0.0, 0.0

    # Control-point offset: small random arc, ~5-15 % of move length
    offset = length * random.uniform(0.05, 0.15) * random.choice([-1, 1])
    cp = np.array([dx / 2 + px * offset, dy / 2 + py * offset])

    p0 = np.array([0.0, 0.0])
    p2 = np.array([float(dx), float(dy)])

    prev = p0.copy()
    for i in range(1, steps + 1):
        t = _ease_out_cubic(i / steps)
        cur = _quad_bezier(p0, cp, p2, t)
        step = cur - prev
        ix, iy = int(round(step[0])), int(round(step[1]))
        if ix != 0 or iy != 0:
            _mouse_rel(ix, iy)
        prev = cur


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def smooth_move(dx: float, dy: float, speed_x: float, speed_y: float,
                fine_threshold: int = 18):
    """
    Move the mouse toward (dx, dy) relative to the FOV centre.

    speed_x / speed_y: slider value 10–80  →  lerp factor 0.10–0.80.
    Fine movements (within fine_threshold px) skip Bézier for precision.
    """
    sx = speed_x / 100.0
    sy = speed_y / 100.0

    move_x = dx * sx
    move_y = dy * sy

    if abs(dx) <= fine_threshold and abs(dy) <= fine_threshold:
        # Fine precision: direct move
        _mouse_rel(int(round(move_x)), int(round(move_y)))
    else:
        # Larger approach: Bézier curve for naturalness
        bezier_move(move_x, move_y, steps=3)
