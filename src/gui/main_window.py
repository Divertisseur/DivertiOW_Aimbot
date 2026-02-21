"""
DivertiAimbot V2 — PyQt5 main control panel.

Layout
------
  Top bar : app title  ·  status label  ·  FPS badge  ·  big ON/OFF toggle
  Tabs    : Main | Advanced | Profiles
  Status  : capture backend indicator

All settings are push to the worker via a QTimer every 50 ms.
"""

import sys
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QCheckBox, QSlider, QSpinBox,
    QGroupBox, QRadioButton, QPushButton, QLineEdit,
    QComboBox, QButtonGroup, QSizePolicy, QScrollArea,
    QColorDialog, QListWidget, QListWidgetItem,
    QInputDialog, QMessageBox, QFrame,
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QColor, QPixmap, QPainter, QIcon, QFont, QBrush

from utils.profiles import list_profiles, save_profile, load_profile, delete_profile

# ---------------------------------------------------------------------------
# Stylesheet
# ---------------------------------------------------------------------------

QSS = """
QWidget {
    background-color: #13131f;
    color: #d1d1f0;
    font-family: 'Segoe UI', Arial;
    font-size: 13px;
}
/* ── tabs ── */
QTabWidget::pane   { border: 1px solid #2a2a44; background: #13131f; }
QTabBar::tab       { background: #0e0e1a; color: #6666aa; padding: 9px 22px; border: none; }
QTabBar::tab:selected { background: #13131f; color: #a78bfa; border-bottom: 2px solid #7c3aed; }
QTabBar::tab:hover    { color: #c4b5fd; }

/* ── sliders ── */
QSlider::groove:horizontal  { height: 4px; background: #2a2a44; border-radius: 2px; }
QSlider::handle:horizontal  {
    background: #7c3aed; width: 14px; height: 14px;
    margin: -5px 0; border-radius: 7px;
}
QSlider::sub-page:horizontal { background: #7c3aed; border-radius: 2px; }
QSlider::handle:horizontal:hover { background: #a78bfa; }

/* ── checkboxes ── */
QCheckBox::indicator {
    width: 16px; height: 16px;
    border: 2px solid #7c3aed; border-radius: 3px; background: transparent;
}
QCheckBox::indicator:checked { background: #7c3aed; }

/* ── radio ── */
QRadioButton::indicator {
    width: 14px; height: 14px;
    border: 2px solid #7c3aed; border-radius: 7px;
}
QRadioButton::indicator:checked { background: #7c3aed; border-color: #7c3aed; }

/* ── buttons ── */
QPushButton {
    background: #7c3aed; color: white; border: none;
    padding: 7px 16px; border-radius: 6px; font-weight: bold;
}
QPushButton:hover   { background: #9d5fff; }
QPushButton:pressed { background: #5b21b6; }
QPushButton#danger  { background: #dc2626; }
QPushButton#danger:hover { background: #ef4444; }
QPushButton#neutral { background: #2a2a44; }
QPushButton#neutral:hover { background: #3d3d5e; }

/* ── big toggle ── */
QPushButton#bigToggle {
    font-size: 15px; font-weight: bold; padding: 10px 26px;
    border-radius: 8px; background: #2a2a44; color: #d1d1f0;
}
QPushButton#bigToggle[active=true]  { background: #16a34a; color: white; }
QPushButton#bigToggle[active=false] { background: #2a2a44; color: #6666aa; }

/* ── inputs ── */
QLineEdit, QSpinBox, QComboBox {
    background: #1e1e30; border: 1px solid #3d3d5e;
    border-radius: 5px; padding: 5px 8px; color: #d1d1f0;
}
QComboBox::drop-down { border: none; }
QComboBox::down-arrow { image: none; border: none; }

/* ── groups ── */
QGroupBox {
    border: 1px solid #2a2a44; border-radius: 8px;
    margin-top: 14px; padding-top: 6px;
    color: #6666aa; font-weight: bold;
}
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; }

/* ── list ── */
QListWidget {
    background: #1e1e30; border: 1px solid #3d3d5e;
    border-radius: 5px; padding: 4px;
}
QListWidget::item:selected { background: #7c3aed; color: white; border-radius: 3px; }

/* ── scrollbar ── */
QScrollBar:vertical { width: 6px; background: #13131f; }
QScrollBar::handle:vertical { background: #3d3d5e; border-radius: 3px; min-height: 20px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }

/* ── header ── */
QFrame#header { background: #0e0e1a; border-bottom: 1px solid #2a2a44; }

/* ── separator ── */
QFrame[frameShape="4"], QFrame[frameShape="5"] { color: #2a2a44; }

/* ── status label ── */
QLabel#status { color: #6b6baa; font-size: 12px; }
QLabel#fps    { color: #a78bfa; font-weight: bold; font-size: 13px; }
"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

HOTKEY_MAP = {
    "Insert":     0x2D,
    "Home":       0x24,
    "End":        0x23,
    "Page Up":    0x21,
    "Page Down":  0x22,
    "Pause":      0x13,
    "Scroll Lock":0x91,
    "F1":  0x70, "F2":  0x71, "F3":  0x72, "F4":  0x73,
    "F5":  0x74, "F6":  0x75, "F7":  0x76, "F8":  0x77,
    "F9":  0x78, "F10": 0x79, "F11": 0x7A, "F12": 0x7B,
    "Num 0": 0x60, "Num 1": 0x61, "Num 2": 0x62, "Num 3": 0x63,
    "Num 4": 0x64, "Num 5": 0x65, "Num 6": 0x66, "Num 7": 0x67,
    "Num 8": 0x68, "Num 9": 0x69,
}


def _labelled_slider(label: str, lo: int, hi: int, default: int,
                     unit: str = "", parent=None):
    """Return (container QWidget, QSlider, value QLabel)."""
    w   = QWidget(parent)
    lay = QVBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(2)

    top = QHBoxLayout()
    top.addWidget(QLabel(label))
    val_lbl = QLabel(f"{default}{unit}")
    val_lbl.setAlignment(Qt.AlignRight)
    val_lbl.setStyleSheet("color:#a78bfa;")
    top.addWidget(val_lbl)
    lay.addLayout(top)

    slider = QSlider(Qt.Horizontal)
    slider.setRange(lo, hi)
    slider.setValue(default)
    slider.valueChanged.connect(
        lambda v, lbl=val_lbl, u=unit: lbl.setText(f"{v}{u}")
    )
    lay.addWidget(slider)
    return w, slider, val_lbl


def _color_swatch(color: tuple) -> QPixmap:
    pix = QPixmap(36, 22)
    pix.fill(QColor(*[int(c) for c in color]))
    return pix


# ---------------------------------------------------------------------------
# Main window
# ---------------------------------------------------------------------------

class MainWindow(QMainWindow):
    def __init__(self, worker=None):
        super().__init__()
        self._worker = worker
        self._color  = (215, 40, 215)

        self.setWindowTitle("DivertiAimbot V2.0")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.setStyleSheet(QSS)
        self.setMinimumWidth(460)

        # ── central widget ──────────────────────────────────────────── #
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── header ──────────────────────────────────────────────────── #
        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(62)
        h_lay  = QHBoxLayout(header)
        h_lay.setContentsMargins(16, 8, 16, 8)

        title = QLabel("🎯 DivertiAimbot")
        title.setStyleSheet("font-size:17px; font-weight:bold; color:#a78bfa;")
        h_lay.addWidget(title)

        h_lay.addStretch()

        self._status_lbl = QLabel("Idle")
        self._status_lbl.setObjectName("status")
        h_lay.addWidget(self._status_lbl)

        self._fps_lbl = QLabel("-- FPS")
        self._fps_lbl.setObjectName("fps")
        self._fps_lbl.setFixedWidth(80)
        self._fps_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        h_lay.addWidget(self._fps_lbl)

        h_lay.addSpacing(8)

        # Drag handle (frameless window)
        self._drag_pos = None

        # Close + minimise buttons
        for sym, cb in [("−", self.showMinimized), ("✕", self.hide)]:
            btn = QPushButton(sym)
            btn.setObjectName("neutral")
            btn.setFixedSize(30, 30)
            btn.clicked.connect(cb)
            h_lay.addWidget(btn)

        root.addWidget(header)

        # ── tabs ────────────────────────────────────────────────────── #
        self._tabs = QTabWidget()
        root.addWidget(self._tabs)

        scroll_main = QScrollArea()
        scroll_main.setWidgetResizable(True)
        scroll_main.setFrameShape(QFrame.NoFrame)
        scroll_main.setWidget(self._build_main_tab())
        self._tabs.addTab(scroll_main, "Main")

        scroll_adv = QScrollArea()
        scroll_adv.setWidgetResizable(True)
        scroll_adv.setFrameShape(QFrame.NoFrame)
        scroll_adv.setWidget(self._build_advanced_tab())
        self._tabs.addTab(scroll_adv, "Advanced")

        self._tabs.addTab(self._build_profiles_tab(), "Profiles")

        # ── footer ──────────────────────────────────────────────────── #
        footer = QFrame()
        footer.setFixedHeight(28)
        f_lay  = QHBoxLayout(footer)
        f_lay.setContentsMargins(12, 0, 12, 0)
        self._backend_lbl = QLabel("Backend: …")
        self._backend_lbl.setObjectName("status")
        f_lay.addWidget(self._backend_lbl)
        f_lay.addStretch()
        ver = QLabel("v2.0  ·  by Maël Korchef")
        ver.setObjectName("status")
        f_lay.addWidget(ver)
        root.addWidget(footer)

        # ── config push timer (50 ms) ────────────────────────────────── #
        self._cfg_timer = QTimer(self)
        self._cfg_timer.setInterval(50)
        self._cfg_timer.timeout.connect(self._push_config)
        self._cfg_timer.start()

        self.adjustSize()

    # ================================================================ #
    # Tab builders                                                       #
    # ================================================================ #

    def _build_main_tab(self) -> QWidget:
        w   = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)

        # Big toggle
        self._toggle_btn = QPushButton("⏸  Aimbot OFF")
        self._toggle_btn.setObjectName("bigToggle")
        self._toggle_btn.setProperty("active", False)
        self._toggle_btn.setCheckable(True)
        self._toggle_btn.toggled.connect(self._on_toggle_btn)
        lay.addWidget(self._toggle_btn)

        # ── Aimbot group ── #
        g1 = QGroupBox("Aimbot")
        g1_lay = QVBoxLayout(g1)
        self._cb_sniper     = QCheckBox("Sniper mode (right-click)")
        self._cb_only_click = QCheckBox("Only while clicking  (disable for triggerbot)")
        self._cb_only_click.setChecked(True)
        self._cb_triggerbot = QCheckBox("Triggerbot (experimental)")
        for cb in (self._cb_sniper, self._cb_only_click, self._cb_triggerbot):
            g1_lay.addWidget(cb)
        lay.addWidget(g1)

        # ── Movement group ── #
        g2 = QGroupBox("Aim movement")
        g2_lay = QVBoxLayout(g2)
        self._sl_speedX_w, self._sl_speedX, _ = _labelled_slider("Speed X", 10, 80, 60)
        self._sl_speedY_w, self._sl_speedY, _ = _labelled_slider("Speed Y", 10, 80, 60)
        self._sl_fov_w,    self._sl_fov,    _ = _labelled_slider("FOV",     20, 512, 160, " px")
        for sw in (self._sl_speedX_w, self._sl_speedY_w, self._sl_fov_w):
            g2_lay.addWidget(sw)

        # Aim preference
        aim_row = QHBoxLayout()
        aim_row.addWidget(QLabel("Aim preference:"))
        self._aim_group  = QButtonGroup(self)
        self._rb_body    = QRadioButton("Body")
        self._rb_head    = QRadioButton("Head")
        self._rb_feet    = QRadioButton("Feet")
        self._rb_body.setChecked(True)
        for rb in (self._rb_body, self._rb_head, self._rb_feet):
            self._aim_group.addButton(rb)
            aim_row.addWidget(rb)
        g2_lay.addLayout(aim_row)
        lay.addWidget(g2)

        # ── Visuals group ── #
        g3 = QGroupBox("Overlay visuals")
        g3_lay = QVBoxLayout(g3)
        vis_row1 = QHBoxLayout()
        vis_row2 = QHBoxLayout()
        self._cb_overlay  = QCheckBox("Bounding box");  self._cb_overlay.setChecked(True)
        self._cb_fov_circ = QCheckBox("FOV circle");    self._cb_fov_circ.setChecked(True)
        self._cb_texts    = QCheckBox("Texts");         self._cb_texts.setChecked(True)
        self._cb_outlines = QCheckBox("Outlines")
        for cb in (self._cb_overlay, self._cb_fov_circ):
            vis_row1.addWidget(cb)
        for cb in (self._cb_texts, self._cb_outlines):
            vis_row2.addWidget(cb)
        g3_lay.addLayout(vis_row1)
        g3_lay.addLayout(vis_row2)
        lay.addWidget(g3)

        lay.addStretch()
        return w

    def _build_advanced_tab(self) -> QWidget:
        w   = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)

        # ── Colour detection ── #
        g1 = QGroupBox("Colour detection")
        g1_lay = QVBoxLayout(g1)

        col_row = QHBoxLayout()
        self._btn_color = QPushButton("Pick colour")
        self._btn_color.clicked.connect(self._on_pick_color)
        col_row.addWidget(self._btn_color)
        self._color_swatch = QLabel()
        self._color_swatch.setPixmap(_color_swatch(self._color))
        self._color_swatch.setFixedSize(50, 28)
        self._color_swatch.setStyleSheet("border: 1px solid #3d3d5e; border-radius: 4px;")
        col_row.addWidget(self._color_swatch)
        col_row.addStretch()
        g1_lay.addLayout(col_row)

        self._sl_tol_w, self._sl_tol, _ = _labelled_slider("Tolerance", 1, 100, 48)
        g1_lay.addWidget(self._sl_tol_w)

        self._cb_ignore_v  = QCheckBox("H+S only — ignore brightness (recommended)")
        self._cb_ignore_v.setChecked(True)
        self._cb_adaptive  = QCheckBox("Adaptive tolerance (auto-tighten when too many pixels)")
        self._cb_use_gpu   = QCheckBox("GPU acceleration via CuPy (requires NVIDIA + cupy)")
        for cb in (self._cb_ignore_v, self._cb_adaptive, self._cb_use_gpu):
            g1_lay.addWidget(cb)
        lay.addWidget(g1)

        # ── Tracking ── #
        g2 = QGroupBox("Tracking & prediction")
        g2_lay = QVBoxLayout(g2)
        self._cb_kalman = QCheckBox("Kalman filter (smooth tracking + velocity estimation)")
        self._cb_kalman.setChecked(True)
        g2_lay.addWidget(self._cb_kalman)
        self._sl_look_w, self._sl_look, _ = _labelled_slider(
            "Prediction lookahead", 0, 120, 30, " ms")
        g2_lay.addWidget(self._sl_look_w)
        lay.addWidget(g2)

        # ── Human-like ── #
        g3 = QGroupBox("Human-like behaviour")
        g3_lay = QVBoxLayout(g3)
        self._sl_jitter_w,   self._sl_jitter,   _ = _labelled_slider("Aim jitter", 0, 50, 0, " px")
        self._sl_react_w,    self._sl_react,    _ = _labelled_slider(
            "Reaction delay", 0, 300, 0, " ms")
        for sw in (self._sl_jitter_w, self._sl_react_w):
            g3_lay.addWidget(sw)
        lay.addWidget(g3)

        # ── System ── #
        g4 = QGroupBox("System")
        g4_lay = QVBoxLayout(g4)

        screen_row = QHBoxLayout()
        screen_row.addWidget(QLabel("Screen ID:"))
        self._spin_screen = QSpinBox()
        self._spin_screen.setRange(0, 9)
        self._spin_screen.setValue(1)
        self._spin_screen.setFixedWidth(60)
        screen_row.addWidget(self._spin_screen)
        screen_row.addStretch()
        g4_lay.addLayout(screen_row)

        key_row = QHBoxLayout()
        key_row.addWidget(QLabel("Hide/show hotkey:"))
        self._combo_hotkey = QComboBox()
        self._combo_hotkey.addItems(list(HOTKEY_MAP.keys()))
        self._combo_hotkey.setCurrentText("Insert")
        self._combo_hotkey.setFixedWidth(130)
        key_row.addWidget(self._combo_hotkey)
        key_row.addStretch()
        g4_lay.addLayout(key_row)

        obs_row = QHBoxLayout()
        obs_row.addWidget(QLabel("OBS window name:"))
        self._obs_input = QLineEdit("Projecteur fenêtré (source) - Capture de Jeu")
        obs_row.addWidget(self._obs_input)
        g4_lay.addLayout(obs_row)

        lay.addWidget(g4)
        lay.addStretch()
        return w

    def _build_profiles_tab(self) -> QWidget:
        w   = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)

        lay.addWidget(QLabel("Save and load full settings profiles as JSON files.",
                             styleSheet="color:#6666aa;"))

        self._profile_list = QListWidget()
        self._profile_list.setMinimumHeight(160)
        lay.addWidget(self._profile_list)
        self._refresh_profiles()

        name_row = QHBoxLayout()
        name_row.addWidget(QLabel("Profile name:"))
        self._profile_name = QLineEdit()
        self._profile_name.setPlaceholderText("my-profile")
        name_row.addWidget(self._profile_name)
        lay.addLayout(name_row)

        btn_row = QHBoxLayout()
        save_btn = QPushButton("💾  Save")
        load_btn = QPushButton("📂  Load")
        load_btn.setObjectName("neutral")
        del_btn  = QPushButton("🗑  Delete")
        del_btn.setObjectName("danger")
        save_btn.clicked.connect(self._on_save_profile)
        load_btn.clicked.connect(self._on_load_profile)
        del_btn.clicked.connect(self._on_delete_profile)
        for b in (save_btn, load_btn, del_btn):
            btn_row.addWidget(b)
        lay.addLayout(btn_row)
        lay.addStretch()
        return w

    # ================================================================ #
    # Worker wiring (called by main.py after worker is ready)           #
    # ================================================================ #

    def attach_worker(self, worker):
        self._worker = worker
        worker.fps_updated.connect(self._on_fps)
        worker.status_updated.connect(self._on_status)
        worker.backend_ready.connect(self._on_backend)

    # ================================================================ #
    # Slots                                                              #
    # ================================================================ #

    def _on_toggle_btn(self, checked: bool):
        self._toggle_btn.setText("▶  Aimbot ON" if checked else "⏸  Aimbot OFF")
        self._toggle_btn.setProperty("active", checked)
        # Force style re-evaluation
        self._toggle_btn.style().unpolish(self._toggle_btn)
        self._toggle_btn.style().polish(self._toggle_btn)
        if hasattr(self, "_tray"):
            self._tray.set_aimbot_state(checked)

    def toggle_aimbot(self):
        self._toggle_btn.setChecked(not self._toggle_btn.isChecked())

    def _on_fps(self, fps: float):
        self._fps_lbl.setText(f"{int(fps)} FPS")

    def _on_status(self, msg: str):
        self._status_lbl.setText(msg)

    def _on_backend(self, name: str):
        self._backend_lbl.setText(f"Backend: {name}")

    def _on_pick_color(self):
        initial = QColor(*[int(c) for c in self._color])
        color = QColorDialog.getColor(initial, self, "Pick detection colour")
        if color.isValid():
            self._color = (color.red(), color.green(), color.blue())
            self._color_swatch.setPixmap(_color_swatch(self._color))

    # ── profiles ──────────────────────────────────────────────────── #

    def _refresh_profiles(self):
        self._profile_list.clear()
        for name in list_profiles():
            self._profile_list.addItem(QListWidgetItem(name))

    def _on_save_profile(self):
        name = self._profile_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Enter a profile name.")
            return
        save_profile(name, self._build_config())
        self._refresh_profiles()

    def _on_load_profile(self):
        sel = self._profile_list.currentItem()
        if not sel:
            return
        cfg = load_profile(sel.text())
        if cfg:
            self._apply_config(cfg)

    def _on_delete_profile(self):
        sel = self._profile_list.currentItem()
        if not sel:
            return
        delete_profile(sel.text())
        self._refresh_profiles()

    # ================================================================ #
    # Config build / apply                                              #
    # ================================================================ #

    def _build_config(self) -> dict:
        aim = ("head" if self._rb_head.isChecked()
               else "feet" if self._rb_feet.isChecked()
               else "body")
        return {
            "toggled":           self._toggle_btn.isChecked(),
            "sniper_mode":       self._cb_sniper.isChecked(),
            "only_click":        self._cb_only_click.isChecked(),
            "triggerbot":        self._cb_triggerbot.isChecked(),
            "speed_x":           self._sl_speedX.value(),
            "speed_y":           self._sl_speedY.value(),
            "fov":               self._sl_fov.value(),
            "aim_preference":    aim,
            "show_overlay":      self._cb_overlay.isChecked(),
            "show_fov":          self._cb_fov_circ.isChecked(),
            "show_text":         self._cb_texts.isChecked(),
            "show_outlines":     self._cb_outlines.isChecked(),
            # Advanced
            "color":             self._color,
            "tolerance":         self._sl_tol.value(),
            "ignore_v":          self._cb_ignore_v.isChecked(),
            "adaptive_tolerance":self._cb_adaptive.isChecked(),
            "use_gpu":           self._cb_use_gpu.isChecked(),
            "kalman":            self._cb_kalman.isChecked(),
            "lookahead_ms":      self._sl_look.value(),
            "jitter":            self._sl_jitter.value(),
            "reaction_delay_ms": self._sl_react.value(),
            "screen_id":         self._spin_screen.value(),
            "hotkey":            HOTKEY_MAP.get(self._combo_hotkey.currentText(), 0x2D),
            "obs_window":        self._obs_input.text(),
        }

    def _apply_config(self, cfg: dict):
        self._toggle_btn.setChecked(cfg.get("toggled", False))
        self._cb_sniper.setChecked(cfg.get("sniper_mode", False))
        self._cb_only_click.setChecked(cfg.get("only_click", True))
        self._cb_triggerbot.setChecked(cfg.get("triggerbot", False))
        self._sl_speedX.setValue(cfg.get("speed_x", 60))
        self._sl_speedY.setValue(cfg.get("speed_y", 60))
        self._sl_fov.setValue(cfg.get("fov", 160))
        aim = cfg.get("aim_preference", "body")
        {"head": self._rb_head, "feet": self._rb_feet, "body": self._rb_body}[aim].setChecked(True)
        self._cb_overlay.setChecked(cfg.get("show_overlay", True))
        self._cb_fov_circ.setChecked(cfg.get("show_fov", True))
        self._cb_texts.setChecked(cfg.get("show_text", True))
        self._cb_outlines.setChecked(cfg.get("show_outlines", False))
        c = cfg.get("color", (215, 40, 215))
        self._color = tuple(c)
        self._color_swatch.setPixmap(_color_swatch(self._color))
        self._sl_tol.setValue(cfg.get("tolerance", 48))
        self._cb_ignore_v.setChecked(cfg.get("ignore_v", True))
        self._cb_adaptive.setChecked(cfg.get("adaptive_tolerance", False))
        self._cb_use_gpu.setChecked(cfg.get("use_gpu", False))
        self._cb_kalman.setChecked(cfg.get("kalman", True))
        self._sl_look.setValue(cfg.get("lookahead_ms", 30))
        self._sl_jitter.setValue(cfg.get("jitter", 0))
        self._sl_react.setValue(cfg.get("reaction_delay_ms", 0))
        self._spin_screen.setValue(cfg.get("screen_id", 1))
        self._obs_input.setText(cfg.get("obs_window", ""))

    def _push_config(self):
        if self._worker:
            self._worker.set_config(self._build_config())

    # ================================================================ #
    # Frameless window drag                                             #
    # ================================================================ #

    def mousePressEvent(self, ev):
        if ev.button() == Qt.LeftButton:
            self._drag_pos = ev.globalPos() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, ev):
        if ev.buttons() == Qt.LeftButton and self._drag_pos is not None:
            self.move(ev.globalPos() - self._drag_pos)

    def mouseReleaseEvent(self, ev):
        self._drag_pos = None
