"""
AimbotWorker — QThread that runs the complete aimbot loop.

The thread owns:
  - ScreenCapture  (dxcam / mss backend)
  - KalmanTracker  (target position + velocity estimation)
  - pyMeow overlay

The GUI updates the config dict via set_config() at any time; the mutex
ensures the worker always sees a consistent snapshot.
"""

import threading
import random
from time import time, sleep
from ctypes import windll

import numpy as np
import pyMeow as pm
from PyQt5.QtCore import QThread, pyqtSignal
from win32gui import GetForegroundWindow, GetWindowText
from mss.windows import MSS as _mss

from .capture  import ScreenCapture
from .detector import detect
from .tracker  import KalmanTracker
from .mouse    import smooth_move
from . import overlay as ov

# Cache monitor list once (doesn't change at runtime)
_MONITORS = _mss().monitors


class AimbotWorker(QThread):
    fps_updated    = pyqtSignal(float)  # actual measured FPS
    status_updated = pyqtSignal(str)    # text for the status bar
    backend_ready  = pyqtSignal(str)    # capture backend name ("dxcam" / "mss")

    # ------------------------------------------------------------------ #
    #  Lifecycle                                                           #
    # ------------------------------------------------------------------ #

    def __init__(self, parent=None):
        super().__init__(parent)
        self._cfg:   dict    = {}
        self._lock           = threading.Lock()
        self._running        = True

    def set_config(self, cfg: dict):
        with self._lock:
            self._cfg = cfg.copy()

    def stop(self):
        self._running = False

    # ------------------------------------------------------------------ #
    #  Main loop                                                           #
    # ------------------------------------------------------------------ #

    def run(self):
        pm.overlay_init(fps=999, title="DivertiAimbot")

        capture = ScreenCapture()
        self.backend_ready.emit(capture.backend)

        tracker        = KalmanTracker()
        target_seen_at: float | None = None

        frame_times:    list[float] = []
        last_fps_emit   = time()

        while pm.overlay_loop() and self._running:
            t0 = time()

            with self._lock:
                cfg = self._cfg.copy()

            if not cfg:
                pm.begin_drawing()
                pm.end_drawing()
                continue

            # ── geometry ─────────────────────────────────────────────── #
            screen_id = cfg.get("screen_id", 1)
            mon       = _MONITORS[screen_id] if screen_id < len(_MONITORS) else _MONITORS[1]
            fov       = int(cfg.get("fov", 160))
            w, h      = mon["width"], mon["height"]
            cx, cy    = w // 2, h // 2
            left, top = cx - fov, cy - fov

            # ── key binding ───────────────────────────────────────────── #
            key = 0x02 if cfg.get("sniper_mode", False) else 0x01

            # ── only run while Overwatch is focused ───────────────────── #
            if GetWindowText(GetForegroundWindow()) != "Overwatch":
                ov.draw([], [], fov, cfg.get("show_fov", True), False, False,
                        cfg.get("show_text", True), cx, cy, False)
                self.status_updated.emit("Waiting for Overwatch…")
                continue

            # ── capture ───────────────────────────────────────────────── #
            image = capture.grab(left, top, left + fov * 2, top + fov * 2)

            # ── detection ─────────────────────────────────────────────── #
            clusters = detect(
                image,
                cfg.get("color", (215, 40, 215)),
                cfg.get("tolerance", 48),
                adaptive  = cfg.get("adaptive_tolerance", False),
                ignore_v  = cfg.get("ignore_v", True),
                use_gpu   = cfg.get("use_gpu", False),
            )

            # ── pick closest cluster to crosshair ─────────────────────── #
            best_cluster = None
            if clusters:
                best_dist = float("inf")
                for xl, yl, area, npx in clusters:
                    xs = np.array(xl, dtype=np.float32)
                    ys = np.array(yl, dtype=np.float32)
                    d  = (xs.mean() - fov) ** 2 + (ys.mean() - fov) ** 2
                    if d < best_dist:
                        best_dist    = d
                        best_cluster = (xl, yl, area, npx)

            is_valid = best_cluster is not None

            # ── overlay ───────────────────────────────────────────────── #
            if is_valid:
                xl, yl, _, _ = best_cluster
                ov.draw(xl, yl, fov,
                        cfg.get("show_fov", True),
                        cfg.get("show_outlines", False),
                        cfg.get("show_overlay", True),
                        cfg.get("show_text", True),
                        cx, cy, True)
            else:
                ov.draw([], [], fov,
                        cfg.get("show_fov", True),
                        False, False,
                        cfg.get("show_text", True),
                        cx, cy, False)

            # ── aim logic ─────────────────────────────────────────────── #
            if is_valid:
                self.status_updated.emit("Enemy detected ✓")

                xl, yl, _, _ = best_cluster
                xs = np.array(xl, dtype=np.float32)
                ys = np.array(yl, dtype=np.float32)
                raw_x = float(xs.mean())
                raw_y = float(ys.mean())

                # Aim preference (local FOV coords relative to top-left of FOV)
                pref = cfg.get("aim_preference", "body")
                if   pref == "head":  raw_y -= 30
                elif pref == "body":  raw_y -= 10
                elif pref == "feet":  raw_y += 25

                # Jitter
                jitter = int(cfg.get("jitter", 0))
                if jitter:
                    raw_x += random.randint(-jitter, jitter)
                    raw_y += random.randint(-jitter, jitter)

                # Reaction delay
                now = time()
                if target_seen_at is None:
                    target_seen_at = now
                delay_ms = cfg.get("reaction_delay_ms", 0)
                ready    = (now - target_seen_at) * 1000 >= delay_ms

                if ready:
                    # Kalman filter + prediction
                    if cfg.get("kalman", True):
                        raw_x, raw_y = tracker.update(raw_x, raw_y)
                        pred = tracker.predict_ahead(cfg.get("lookahead_ms", 30))
                        if pred:
                            raw_x, raw_y = pred

                    dx = raw_x - fov   # offset from FOV centre (local coords)
                    dy = raw_y - fov

                    # Triggerbot
                    if cfg.get("triggerbot", False):
                        if abs(dx) < 18 and abs(dy) < 35:
                            windll.user32.mouse_event(0x0002, 0, 0, 0, 0)  # LB down
                        else:
                            windll.user32.mouse_event(0x0004, 0, 0, 0, 0)  # LB up

                    # Mouse movement
                    toggled    = cfg.get("toggled", False)
                    only_click = cfg.get("only_click", True)
                    should_aim = toggled and (
                        not only_click or windll.user32.GetKeyState(key) > 1
                    )
                    if should_aim:
                        smooth_move(dx, dy,
                                    cfg.get("speed_x", 60),
                                    cfg.get("speed_y", 60))

            else:
                # Target lost
                self.status_updated.emit("Searching…")
                tracker.reset()
                target_seen_at = None
                if cfg.get("triggerbot", False):
                    windll.user32.mouse_event(0x0004, 0, 0, 0, 0)  # release LB

            # ── FPS telemetry ─────────────────────────────────────────── #
            dt = time() - t0
            frame_times.append(dt)
            if time() - last_fps_emit >= 1.0:
                if frame_times:
                    avg = sum(frame_times) / len(frame_times)
                    self.fps_updated.emit(1.0 / avg if avg > 0 else 999.0)
                frame_times.clear()
                last_fps_emit = time()

        capture.release()
