from __future__ import annotations

from typing import Any

from AnimaDesktop.objects.base_object import BaseObject
from AnimaDesktop.objects.animated_object import AnimatedObject
from AnimaDesktop.objects.image_object import ImageObject
from AnimaDesktop.objects.video_object import VideoObject
from AnimaDesktop.objects.spritesheet_object import SpriteSheetObject


DesktopObject = BaseObject


class DesktopObjectManager:
    def __init__(self) -> None:
        self.objects: list[DesktopObject] = []

    def add_object(self, obj: DesktopObject) -> DesktopObject:
        self.objects.append(obj)
        return obj

    def remove_object(self, obj_id: str) -> bool:
        before = len(self.objects)
        self.objects = [obj for obj in self.objects if obj.id != obj_id]
        return len(self.objects) != before

    def get_object(self, obj_id: str) -> DesktopObject | None:
        for obj in self.objects:
            if obj.id == obj_id:
                return obj
        return None

    def to_dict(self) -> list[dict[str, Any]]:
        return [obj.to_dict() for obj in self.objects]

    def from_dict(self, payload: list[dict[str, Any]]) -> None:
        self.objects = [BaseObject.from_dict(item) for item in payload]

    @staticmethod
    def create_from_file(file_path: str, *, title: str | None = None) -> DesktopObject:
        suffix = file_path.lower().rsplit('.', 1)[-1] if '.' in file_path else ''
        if suffix in {"gif", "webp", "apng"}:
            obj = AnimatedObject(file_path=file_path, title=title or file_path.rsplit('\\', 1)[-1].rsplit('/', 1)[-1])
        elif suffix in {"mp4", "mov", "avi", "mkv"}:
            obj = VideoObject(file_path=file_path, title=title or file_path.rsplit('\\', 1)[-1].rsplit('/', 1)[-1])
        elif suffix in {"png", "jpg", "jpeg", "bmp"}:
            obj = ImageObject(file_path=file_path, title=title or file_path.rsplit('\\', 1)[-1].rsplit('/', 1)[-1])
        else:
            obj = ImageObject(file_path=file_path, title=title or file_path.rsplit('\\', 1)[-1].rsplit('/', 1)[-1])
        return obj
