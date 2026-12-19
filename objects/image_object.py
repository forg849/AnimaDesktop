from __future__ import annotations

from .base_object import BaseObject


class ImageObject(BaseObject):
    def __init__(self, **kwargs) -> None:
        super().__init__(object_type="image", **kwargs)
