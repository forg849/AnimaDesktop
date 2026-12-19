from __future__ import annotations

import json
from pathlib import Path


class AppConfig:
    def __init__(self, root_dir: str | Path | None = None) -> None:
        if root_dir is None:
            root_dir = Path(__file__).resolve().parents[1]
        self.root_dir = Path(root_dir)
        self.config_path = self.root_dir / "app_settings.json"
        self.data = {
            "theme": "dark",
            "default_opacity": 1.0,
            "default_volume": 1.0,
            "click_through": False,
            "always_on_top": True,
            "start_with_windows": False,
            "minimize_to_tray": True,
            "close_to_tray": True,
            "fps_limit": 60,
            "language": "en",
        }
        self.load()

    def load(self) -> None:
        if self.config_path.exists():
            try:
                with self.config_path.open("r", encoding="utf-8") as handle:
                    saved = json.load(handle)
                self.data.update(saved)
            except (json.JSONDecodeError, OSError):
                self.data = self.data.copy()

    def save(self) -> None:
        with self.config_path.open("w", encoding="utf-8") as handle:
            json.dump(self.data, handle, indent=2, ensure_ascii=False)
