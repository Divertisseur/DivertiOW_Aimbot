"""
2D constant-velocity Kalman filter for target tracking.

State vector: [x, y, vx, vy]
Measurement:  [x, y]

Predicting a few milliseconds ahead compensates for capture + processing
latency and pre-aims at strafing targets.
"""

from time import time
import numpy as np


class KalmanTracker:
    def __init__(self, process_noise: float = 1.0, measurement_noise: float = 8.0):
        self._q = process_noise
        self._r = measurement_noise
        self.reset()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def reset(self):
        self._x = np.zeros((4, 1), dtype=np.float64)   # [x, y, vx, vy]
        self._P = np.eye(4, dtype=np.float64) * 500.0  # covariance
        self._t: float | None = None
        self._ready = False

    def update(self, mx: float, my: float):
        """Feed a new measurement and return the filtered position."""
        now = time()

        if not self._ready:
            self._x[0, 0] = mx
            self._x[1, 0] = my
            self._ready = True
            self._t = now
            return mx, my

        dt = max(1e-3, now - self._t)
        self._t = now

        # --- Predict ---
        F = self._F(dt)
        Q = np.eye(4, dtype=np.float64) * (self._q * dt ** 2)
        self._x = F @ self._x
        self._P = F @ self._P @ F.T + Q

        # --- Update ---
        H = self._H
        R = np.eye(2, dtype=np.float64) * self._r
        z = np.array([[mx], [my]], dtype=np.float64)
        y = z - H @ self._x
        S = H @ self._P @ H.T + R
        K = self._P @ H.T @ np.linalg.inv(S)
        self._x = self._x + K @ y
        self._P = (np.eye(4) - K @ H) @ self._P

        return float(self._x[0, 0]), float(self._x[1, 0])

    def predict_ahead(self, lookahead_ms: int = 40):
        """Return predicted position `lookahead_ms` milliseconds in the future."""
        if not self._ready:
            return None
        dt = lookahead_ms / 1000.0
        px = float(self._x[0, 0]) + float(self._x[2, 0]) * dt
        py = float(self._x[1, 0]) + float(self._x[3, 0]) * dt
        return px, py

    @property
    def is_ready(self) -> bool:
        return self._ready

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _F(dt: float) -> np.ndarray:
        return np.array([
            [1, 0, dt, 0],
            [0, 1, 0, dt],
            [0, 0, 1,  0],
            [0, 0, 0,  1],
        ], dtype=np.float64)

    _H = np.array([[1, 0, 0, 0],
                   [0, 1, 0, 0]], dtype=np.float64)
