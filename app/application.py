from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QApplication

from AnimaDesktop.app.config import AppConfig
from AnimaDesktop.core.object_manager import DesktopObject, DesktopObjectManager
from AnimaDesktop.core.project_manager import ProjectManager
from AnimaDesktop.desktop.window_manager import DesktopWindowManager


class AnimaApplication:
    def __init__(self, argv=None) -> None:
        self.app = QApplication.instance() or QApplication(argv or [])
        self.root_dir = Path(__file__).resolve().parents[1]
        self.config = AppConfig(self.root_dir)
        self.object_manager = DesktopObjectManager()
        self.project_manager = ProjectManager(self.root_dir)
        self.window_manager = DesktopWindowManager()

        self._install_default_objects()

    def _install_default_objects(self) -> None:
        sample = DesktopObject(
            title="Sample",
            object_type="image",
            position_x=200,
            position_y=200,
            width=240,
            height=240,
            opacity=1.0,
            visible=True,
            click_through=False,
        )
        self.object_manager.add_object(sample)
        window = self.window_manager.create_window(sample.id, sample.title)
        window.show()

    def add_image_object(self, file_path: str, *, title: str | None = None, remove_background: bool = False, background_tolerance: int = 22) -> DesktopObject:
        obj = self.object_manager.create_from_file(file_path, title=title)
        obj.width = 220
        obj.height = 220
        obj.opacity = float(self.config.data.get("default_opacity", 1.0))
        obj.position_x = 200
        obj.position_y = 200
        obj.remove_background = remove_background
        obj.background_tolerance = background_tolerance
        self.object_manager.add_object(obj)
        window = self.window_manager.create_window(obj.id, obj.title)
        window.set_media(file_path, remove_background=remove_background, background_tolerance=background_tolerance)
        window.show()
        return obj

    def update_image_object(
        self,
        object_id: str,
        *,
        width: int | None = None,
        height: int | None = None,
        remove_background: bool | None = None,
        background_tolerance: int | None = None,
        playback_speed: float | None = None,
    ) -> DesktopObject | None:
        obj = self.object_manager.get_object(object_id)
        window = self.window_manager.windows.get(object_id)
        if obj is None or window is None:
            return None
        if width is not None:
            obj.width = max(40, int(width))
        if height is not None:
            obj.height = max(40, int(height))
        if remove_background is not None:
            obj.remove_background = remove_background
        if background_tolerance is not None:
            obj.background_tolerance = max(0, min(80, int(background_tolerance)))
        if playback_speed is not None:
            obj.playback_speed = max(0.25, min(4.0, float(playback_speed)))
            window.set_playback_speed(obj.playback_speed)
        if remove_background is not None or background_tolerance is not None:
            window.set_media(
                obj.file_path,
                remove_background=obj.remove_background,
                background_tolerance=obj.background_tolerance,
            )
        window.set_size(obj.width, obj.height)
        return obj

    def remove_image_object(self, object_id: str) -> bool:
        if not self.object_manager.remove_object(object_id):
            return False
        self.window_manager.remove_window(object_id)
        return True

    def save_project(self, name: str = "default") -> None:
        payload = {
            "name": name,
            "objects": self.object_manager.to_dict(),
            "settings": self.config.data,
        }
        self.project_manager.save_project(name, payload)

    def load_project(self, name: str = "default") -> None:
        payload = self.project_manager.load_project(name)
        if "settings" in payload:
            self.config.data.update(payload["settings"])
        if "objects" in payload:
            self.object_manager.from_dict(payload["objects"])

    def run(self) -> int:
        return self.app.exec()
