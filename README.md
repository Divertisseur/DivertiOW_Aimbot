# DivertiAimbot

A colour-based aimbot and triggerbot for **Overwatch**, written in Python.  
Works by capturing an OBS window (game capture), detecting enemy outline colours via HSV masking in the FOV region, then moving the mouse toward the closest detected target.

> ⚠️ **For educational purposes only.** Using cheats in online games violates terms of service.

---

## Features

| Category | Feature |
|---|---|
| **Performance** | dxcam DXGI capture (~1 ms) with mss fallback |
| | NumPy vectorized HSV pixel masking |
| | Optional GPU acceleration (CuPy / CUDA) |
| **Accuracy** | scipy connected-component cluster separation |
| | Kalman filter — tracks velocity + predicts ahead |
| | Bézier curved mouse movement with ease-out |
| | Closest-target selection (nearest cluster to crosshair) |
| | Hue+Saturation-only detection (brightness-independent) |
| | Adaptive tolerance auto-tuning |
| **Human-like** | Configurable reaction delay (0–300 ms) |
| | Aim jitter randomness |
| | Randomised Bézier arc per movement |
| **GUI (PyQt5)** | Premium dark-theme tabbed window |
| | Real-time FPS counter |
| | Colour picker with live preview swatch |
| | System tray icon + context menu |
| | JSON settings profiles (save / load / delete) |
| | Hotkey configurator (Insert, F-keys, Numpad…) |
| | Frameless draggable window |

---

## Requirements

```bash
pip install PyQt5 pyMeow Pillow mss pywin32 numpy scipy
# Optional (GPU acceleration):
pip install cupy-cuda12x   # match your CUDA version
# Optional (faster capture):
pip install dxcam
```

---

## Usage

1. Open OBS → add a **Game Capture** source for Overwatch → right-click → *Windowed Projector*.  
   Note the exact title of the projector window.
2. In Overwatch, enable enemy outlines and set the colour to **magenta** (or any easily isolated colour).
3. Run:
   ```bash
   cd src
   python main.py
   ```
4. A GUI panel appears. Configure in the **Main** tab (speeds, FOV, visuals) and **Advanced** tab (colour, Kalman, Bézier, reaction delay).
5. Focus the Overwatch window — the aimbot activates automatically.
6. **Insert** (or your configured key) hides / shows the GUI.  
   The **system tray icon** lets you toggle the aimbot or quit at any time.

---

## Project Structure

```
DivertiAimbot/
│
├── src/                        ← Current version (V2)
│   ├── main.py                 Entry point
│   ├── core/
│   │   ├── capture.py          dxcam / mss screen capture
│   │   ├── detector.py         NumPy HSV detection + scipy clustering
│   │   ├── tracker.py          2D Kalman filter (constant velocity)
│   │   ├── mouse.py            Bézier + ease-out mouse movement
│   │   ├── overlay.py          pyMeow overlay drawing
│   │   └── worker.py           QThread aimbot main loop
│   ├── gui/
│   │   ├── main_window.py      PyQt5 tabbed control panel
│   │   └── tray.py             System tray icon + menu
│   └── utils/
│       └── profiles.py         JSON profile save / load
│
├── profiles/                   ← Saved settings profiles (.json)
├── legacy/                     ← Older versions kept for reference
│   ├── AimbotV1.1.py
│   ├── AimbotV1.1_monolithic.py
│   └── AntiRecoil.py
└── README.md
```

---

## Changelog

### V2.0
- Replaced PySimpleGUI with **PyQt5** — premium dark-theme, frameless, system tray
- **dxcam** DXGI capture backend (~10× lower latency than mss)
- **scipy** connected-component cluster separation — handles multiple enemies in FOV
- **Kalman filter** — tracks target velocity, predicts position ahead of frame latency
- **Bézier curve** mouse movement with ease-out easing + randomised arc
- **H+S only** colour detection — robust across map brightness changes
- **Adaptive tolerance** auto-tightens to filter noise
- Optional **CuPy GPU** acceleration for HSV masking
- **Reaction delay** and configurable **hotkey** settings
- **JSON profiles** — save / load full settings

### V1.2
- NumPy vectorized HSV masking (~10× faster than V1.1)
- Closest-target selection, clean lerp smoothing
- Fixed triggerbot mouse-release bug, fixed overlay FOV offsets
- Single tabbed PySimpleGUI window, live FPS counter, colour swatch

### V1.1
- Modular refactor: GetOutline / CursorSnap / PrintOutline modules
- HSV colour space detection

### V1.0
- Initial monolithic release, RGB detection, Win32 BitBlt capture
