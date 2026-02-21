# DivertiAimbot

A colour-based aimbot and triggerbot for **Overwatch**, written in Python.  
Works by capturing an OBS window (game capture) and detecting enemy outline colours in the FOV region, then moving the mouse towards the closest detected target.

> ⚠️ **For educational purposes only.** Using cheats in online games violates terms of service.

---

## Features

- 🎯 **Colour detection** — targets enemy outlines by HSV colour matching (magenta recommended)
- 🔒 **FOV limiter** — only looks within a configurable circle around your crosshair
- 🤏 **Smooth aim** — adjustable X/Y speed with clean lerp interpolation
- 🧠 **Closest-target logic** — always locks onto the nearest detected enemy, not a random cluster
- 🖱️ **Triggerbot** — auto-fires when the crosshair is close enough to the target
- 💎 **Aim preference** — choose between bodyshots, headshots, or feet
- 🎲 **Aim jitter** — adds optional randomness to look more human
- 🔭 **Sniper mode** — activates only on right-click
- 👁️ **Overlay** — draws bounding boxes, FOV circle, and outlines via pyMeow
- 📊 **Live FPS counter** — shows actual measured FPS in the GUI
- 🎨 **Colour preview** — swatch updates when you pick a new detection colour
- ⌨️ **Insert** — hide / show the GUI at any time

---

## Requirements

```
Python 3.9+
pyMeow
Pillow
mss
PySimpleGUI
pywin32
numpy
```

Install all at once:
```bash
pip install pyMeow Pillow mss PySimpleGUI pywin32 numpy
```

---

## Usage

1. Open OBS and add a **Game Capture** source for Overwatch.  
   Add a **Windowed Projector** for that source (right-click the source → *Windowed Projector*).  
   Note the exact window title (default: `Projecteur fenêtré (source) - Capture de Jeu`).
2. In Overwatch, enable **enemy outlines** and set the outline colour to **magenta** (or any easily isolated colour).
3. Run the aimbot:
   ```bash
   cd src
   python AimbotV1.2.py
   ```
4. A GUI window will appear. Configure your settings:
   - **Main tab** — toggle aimbot, set speeds, FOV, visuals
   - **Advanced tab** — pick detection colour, adjust tolerance, jitter, aim preference, OBS window name
5. Focus the Overwatch window — the aimbot activates automatically.
6. Press **Insert** to hide / show the GUI.

---

## Project Structure

```
DivertiAimbot/
├── src/                    ← Current version (V1.2)
│   ├── AimbotV1.2.py       Main script — GUI + main loop
│   ├── GetOutline.py       Screen capture + NumPy colour detection
│   ├── CursorSnap.py       Mouse movement + triggerbot
│   └── PrintOutline.py     pyMeow overlay drawing
│
├── legacy/                 ← Older versions kept for reference
│   ├── AimbotV1.1.py              Modular V1.1
│   ├── AimbotV1.1_monolithic.py   Single-file monolithic build
│   └── AntiRecoil.py              Standalone anti-recoil script
│
└── README.md
```

---

## Changelog

### V1.2
- Replaced Python pixel loop with **NumPy vectorized** HSV masking (~10× faster)
- **Closest-target selection** — aims at the nearest enemy cluster to the crosshair
- Replaced broken integer-division smoothing with a clean **lerp factor**
- Fixed **triggerbot mouse-release** bug (mouse was left stuck pressed)
- Fixed **overlay offsets** — now derived from FOV instead of hardcoded to 90 px
- Redesigned GUI: **single tabbed window** (Main / Advanced), live FPS counter, colour preview swatch

### V1.1
- Modular refactor: split into `GetOutline`, `CursorSnap`, `PrintOutline` modules
- Switched colour detection to **HSV colour space** for better tolerance control
- Added advanced settings panel (separate window)

### V1.0
- Initial monolithic release
- RGB colour detection with Win32 BitBlt screen capture
"# DivertiOW_Aimbot" 
"# DivertiOW_Aimbot" 
"# DivertiOW_Aimbot" 
"# DivertiOW_Aimbot" 
"# DivertiOW_Aimbot" 
