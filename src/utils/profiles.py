"""
JSON-based settings profiles.
Profiles are stored as <name>.json in the `profiles/` directory at the project root.
"""

import json
from pathlib import Path

# profiles/ sits one level above src/
PROFILES_DIR = Path(__file__).resolve().parent.parent.parent / "profiles"


def _ensure_dir():
    PROFILES_DIR.mkdir(parents=True, exist_ok=True)


def list_profiles() -> list[str]:
    _ensure_dir()
    return sorted(p.stem for p in PROFILES_DIR.glob("*.json"))


def save_profile(name: str, config: dict):
    _ensure_dir()
    path = PROFILES_DIR / f"{name}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)


def load_profile(name: str) -> dict | None:
    path = PROFILES_DIR / f"{name}.json"
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def delete_profile(name: str):
    path = PROFILES_DIR / f"{name}.json"
    if path.exists():
        path.unlink()
