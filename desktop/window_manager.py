from __future__ import annotations

from typing import Dict

from .desktop_window import DesktopWindow


class DesktopWindowManager:
    def __init__(self) -> None:
        self.windows: Dict[str, DesktopWindow] = {}

    def create_window(self, object_id: str, title: str = "Object") -> DesktopWindow:
        window = DesktopWindow(object_id, title)
        self.windows[object_id] = window
        return window

    def remove_window(self, object_id: str) -> None:
        window = self.windows.pop(object_id, None)
        if window is not None:
            window.close()

    def update_window(self, object_id: str, *, x: int, y: int, width: int, height: int, opacity: float, click_through: bool) -> None:
        window = self.windows.get(object_id)
        if window is None:
            return
        window.move(x, y)
        window.resize(width, height)
        window.setWindowOpacity(opacity)
        window.set_click_through(click_through)
