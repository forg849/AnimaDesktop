from __future__ import annotations

from .base_object import BaseObject


class VideoObject(BaseObject):
    def __init__(self, **kwargs) -> None:
        super().__init__(object_type="video", is_animated=True, **kwargs)
