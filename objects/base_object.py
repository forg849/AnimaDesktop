from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import uuid


@dataclass
class BaseObject:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    file_path: str = ""
    title: str = "Object"
    object_type: str = "image"
    position_x: int = 100
    position_y: int = 100
    width: int = 220
    height: int = 220
    opacity: float = 1.0
    rotation: float = 0.0
    visible: bool = True
    locked: bool = False
    click_through: bool = False
    z_index: int = 0
    volume: float = 1.0
    loop: bool = True
    is_animated: bool = False
    source_path: str = ""
    remove_background: bool = False
    background_tolerance: int = 22
    playback_speed: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "file_path": self.file_path,
            "title": self.title,
            "object_type": self.object_type,
            "position_x": self.position_x,
            "position_y": self.position_y,
            "width": self.width,
            "height": self.height,
            "opacity": self.opacity,
            "rotation": self.rotation,
            "visible": self.visible,
            "locked": self.locked,
            "click_through": self.click_through,
            "z_index": self.z_index,
            "volume": self.volume,
            "loop": self.loop,
            "is_animated": self.is_animated,
            "source_path": self.source_path or self.file_path,
            "remove_background": self.remove_background,
            "background_tolerance": self.background_tolerance,
            "playback_speed": self.playback_speed,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BaseObject":
        obj = cls(**data)
        if not obj.source_path and obj.file_path:
            obj.source_path = obj.file_path
        return obj

    @property
    def name(self) -> str:
        return Path(self.file_path).stem if self.file_path else self.title

    def update_position(self, x: int, y: int) -> None:
        self.position_x = x
        self.position_y = y
