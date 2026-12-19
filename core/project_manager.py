from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class ProjectManager:
    def __init__(self, root_dir: str | Path | None = None) -> None:
        if root_dir is None:
            root_dir = Path(__file__).resolve().parents[1]
        self.root_dir = Path(root_dir)
        self.projects_dir = self.root_dir / "projects"
        self.projects_dir.mkdir(parents=True, exist_ok=True)

    def project_path(self, project_name: str) -> Path:
        return self.projects_dir / f"{project_name}.json"

    def save_project(self, project_name: str, payload: dict[str, Any]) -> Path:
        path = self.project_path(project_name)
        with path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
        return path

    def load_project(self, project_name: str) -> dict[str, Any]:
        path = self.project_path(project_name)
        if not path.exists():
            return {"name": project_name, "objects": []}
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def list_projects(self) -> list[str]:
        return sorted(path.stem for path in self.projects_dir.glob("*.json"))
