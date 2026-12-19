from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class UndoStep:
    action: str
    payload: dict[str, Any] = field(default_factory=dict)


class UndoManager:
    def __init__(self) -> None:
        self.history: list[UndoStep] = []
        self.redo_stack: list[UndoStep] = []

    def push(self, action: str, payload: dict[str, Any] | None = None) -> None:
        self.history.append(UndoStep(action=action, payload=payload or {}))
        self.redo_stack.clear()

    def undo(self) -> UndoStep | None:
        if not self.history:
            return None
        step = self.history.pop()
        self.redo_stack.append(step)
        return step

    def redo(self) -> UndoStep | None:
        if not self.redo_stack:
            return None
        step = self.redo_stack.pop()
        self.history.append(step)
        return step
