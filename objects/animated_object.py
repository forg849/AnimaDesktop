from __future__ import annotations

from .base_object import BaseObject


class AnimatedObject(BaseObject):
    def __init__(self, **kwargs) -> None:
        super().__init__(object_type="animated", is_animated=True, **kwargs)
