from __future__ import annotations

import json
from pathlib import Path


class ProfileManager:
    def __init__(self, root_dir: str | Path | None = None) -> None:
        if root_dir is None:
            root_dir = Path(__file__).resolve().parents[1]
        self.root_dir = Path(root_dir)
        self.profiles_dir = self.root_dir / "profiles"
        self.profiles_dir.mkdir(parents=True, exist_ok=True)

    def save_profile(self, name: str, payload: dict) -> Path:
        path = self.profiles_dir / f"{name}.json"
        with path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
        return path

    def load_profile(self, name: str) -> dict:
        path = self.profiles_dir / f"{name}.json"
        if not path.exists():
            return {"name": name, "objects": []}
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def list_profiles(self) -> list[str]:
        return sorted(path.stem for path in self.profiles_dir.glob("*.json"))
