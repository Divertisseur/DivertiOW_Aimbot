"""
Colour-based enemy detection using NumPy vectorized HSV masking + scipy
connected-component clustering.

Optional GPU acceleration via CuPy (requires NVIDIA GPU + cupy installed).
"""

import colorsys
import numpy as np
from PIL import Image
from scipy import ndimage

try:
    import cupy as cp
    _CUPY_OK = True
except ImportError:
    _CUPY_OK = False


def _build_mask(arr: np.ndarray,
                color_h: int, color_s: int, color_v: int,
                tol_h: int, tol_sv: int,
                ignore_v: bool,
                use_gpu: bool) -> np.ndarray:
    """Return a boolean H×W mask matching pixels within tolerance."""
    if use_gpu and _CUPY_OK:
        g = cp.asarray(arr)
        if ignore_v:
            mask_gpu = (
                (g[:, :, 0] > color_h - tol_h)  & (g[:, :, 0] < color_h + tol_h) &
                (g[:, :, 1] > color_s - tol_sv) & (g[:, :, 1] < color_s + tol_sv)
            )
        else:
            mask_gpu = (
                (g[:, :, 0] > color_h - tol_h)  & (g[:, :, 0] < color_h + tol_h) &
                (g[:, :, 1] > color_s - tol_sv) & (g[:, :, 1] < color_s + tol_sv) &
                (g[:, :, 2] > color_v - tol_sv) & (g[:, :, 2] < color_v + tol_sv)
            )
        return cp.asnumpy(mask_gpu)

    # --- CPU path (NumPy) ---
    if ignore_v:
        return (
            (arr[:, :, 0] > color_h - tol_h)  & (arr[:, :, 0] < color_h + tol_h) &
            (arr[:, :, 1] > color_s - tol_sv) & (arr[:, :, 1] < color_s + tol_sv)
        )
    return (
        (arr[:, :, 0] > color_h - tol_h)  & (arr[:, :, 0] < color_h + tol_h) &
        (arr[:, :, 1] > color_s - tol_sv) & (arr[:, :, 1] < color_s + tol_sv) &
        (arr[:, :, 2] > color_v - tol_sv) & (arr[:, :, 2] < color_v + tol_sv)
    )


def detect(image: Image.Image,
           color_rgb: tuple,
           tolerance: float,
           adaptive: bool = False,
           ignore_v: bool = True,
           use_gpu: bool = False,
           min_pixels: int = 50,
           min_area: int = 100,
           min_signature: float = 5.0,
           ) -> list[tuple]:
    """
    Detect pixels matching `color_rgb` in `image`.

    Returns a list of cluster tuples:
        (xloc: list[int], yloc: list[int], area: int, Npixels: int)

    Parameters
    ----------
    image      : RGB PIL Image (the FOV crop)
    color_rgb  : (R, G, B) target colour
    tolerance  : slider value 1–100
    adaptive   : auto-tighten tolerance if too many pixels are hit
    ignore_v   : match only Hue + Saturation (robust to brightness changes)
    use_gpu    : use CuPy for masking if available
    min_pixels : clusters smaller than this are discarded
    min_area   : clusters whose bounding-box area < this are discarded
    min_signature : area/Npixels ratio threshold (filters dots/noise)
    """
    r, g, b = color_rgb[0] / 255.0, color_rgb[1] / 255.0, color_rgb[2] / 255.0
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    color_h  = round(360 * h)
    color_s  = round(255 * s)
    color_v  = round(255 * v)
    tol_h    = int(tolerance * 2)
    tol_sv   = int(tolerance * 2)

    arr = np.array(image.convert("HSV"), dtype=np.int32)
    mask = _build_mask(arr, color_h, color_s, color_v, tol_h, tol_sv, ignore_v, use_gpu)

    # Adaptive tolerance: if absurdly many pixels matched, halve the tolerance
    if adaptive and mask.sum() > 8000:
        tol_h  = max(5, tol_h  // 2)
        tol_sv = max(5, tol_sv // 2)
        mask = _build_mask(arr, color_h, color_s, color_v, tol_h, tol_sv, ignore_v, use_gpu)

    if mask.sum() < min_pixels:
        return []

    # scipy connected-component labelling — separates individual enemy outlines
    labeled, num_features = ndimage.label(mask)
    clusters = []

    for label_id in range(1, num_features + 1):
        comp = labeled == label_id
        ys, xs = np.where(comp)
        n = int(xs.size)
        if n < min_pixels:
            continue

        xmin, xmax = int(xs.min()), int(xs.max())
        ymin, ymax = int(ys.min()), int(ys.max())
        area = (xmax - xmin) * (ymax - ymin)

        if area < min_area:
            continue
        if area / n < min_signature:
            continue
        if (xmax - xmin) < 10:   # too narrow
            continue

        clusters.append((xs.tolist(), ys.tolist(), area, n))

    return clusters
