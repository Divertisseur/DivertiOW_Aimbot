"""
Screen capture backend.
- Primary: dxcam  (DXGI desktop duplication, ~1 ms latency, native NumPy array)
- Fallback: mss   (GDI BitBlt, ~10–15 ms latency)
"""

from PIL import Image

try:
    import dxcam
    _DXCAM_AVAILABLE = True
except ImportError:
    _DXCAM_AVAILABLE = False

from mss.windows import MSS as _mss


class ScreenCapture:
    def __init__(self):
        self._cam = None
        self._using_dxcam = False

        if _DXCAM_AVAILABLE:
            try:
                self._cam = dxcam.create(output_color="RGB")
                self._using_dxcam = True
            except Exception:
                pass

    @property
    def backend(self) -> str:
        return "dxcam" if self._using_dxcam else "mss"

    def grab(self, left: int, top: int, right: int, bottom: int) -> Image.Image:
        """Return an RGB PIL Image of the given screen region."""
        if self._using_dxcam and self._cam is not None:
            frame = self._cam.grab(region=(left, top, right, bottom))
            if frame is not None:
                return Image.fromarray(frame)

        # mss fallback
        bbox = {
            "left":   left,
            "top":    top,
            "width":  right - left,
            "height": bottom - top,
        }
        raw = _mss().grab(bbox)
        return Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")

    def release(self):
        if self._cam is not None:
            del self._cam
            self._cam = None
        self._using_dxcam = False
