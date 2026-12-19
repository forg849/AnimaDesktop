from __future__ import annotations

from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtWidgets import QLabel, QWidget

from AnimaDesktop.media.image_loader import load_media_frames


class DesktopWindow(QWidget):
    """Transparent desktop widget for displaying an object on top of the desktop."""

    def __init__(self, object_id: str, title: str = "Object", parent=None):
        super().__init__(parent)
        self.object_id = object_id
        self.title = title
        self.drag_start = QPoint()
        self.resize_margin = 12
        self.click_through = False
        self._dragging = False
        self._resizing = False
        self._resize_start_size = None
        self._media = None
        self._frame_index = 0
        self._remove_background = False
        self._background_tolerance = 22
        self._playback_speed = 1.0

        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setMouseTracking(True)
        self.resize(220, 220)
        self.setFocusPolicy(Qt.StrongFocus)

        self.media_label = QLabel(self)
        self.media_label.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.media_label.setGeometry(0, 0, self.width(), self.height())
        self.media_label.setStyleSheet("background: transparent;")
        self.media_label.setAlignment(Qt.AlignCenter)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance_frame)

    def set_click_through(self, value: bool) -> None:
        self.click_through = value
        self.setAttribute(Qt.WA_TransparentForMouseEvents, value)

    def set_size(self, width: int, height: int) -> None:
        self.resize(width, height)
        self._update_media_frame()

    def set_media(self, file_path: str | None, remove_background: bool = False, background_tolerance: int = 22) -> None:
        self._remove_background = remove_background
        self._background_tolerance = background_tolerance
        if not file_path:
            self._media = None
            self._timer.stop()
            return
        try:
            self._media = load_media_frames(
                file_path,
                remove_background=self._remove_background,
                background_tolerance=self._background_tolerance,
            )
            self._frame_index = 0
            self._update_media_frame()
            if self._media.is_animated and len(self._media.frames) > 1:
                self._timer.start(self._current_frame_delay())
            else:
                self._timer.stop()
        except Exception:
            self._media = None
            self._timer.stop()

    def set_playback_speed(self, speed: float) -> None:
        self._playback_speed = max(0.25, min(4.0, float(speed)))
        if self._media and self._media.is_animated and len(self._media.frames) > 1:
            self._timer.start(self._current_frame_delay())

    def _current_frame_delay(self) -> int:
        if not self._media or not self._media.delays_ms:
            delay = 100
        else:
            delay = self._media.delays_ms[min(self._frame_index, len(self._media.delays_ms) - 1)]
        return max(30, int(delay / self._playback_speed))

    def _update_media_frame(self) -> None:
        if not self._media or not self._media.frames:
            return
        pixmap = self._media.frames[self._frame_index]
        scaled = pixmap.scaled(self.width(), self.height(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.media_label.setPixmap(scaled)
        self.media_label.setGeometry(0, 0, self.width(), self.height())

    def _advance_frame(self) -> None:
        if not self._media or not self._media.frames:
            return
        self._frame_index = (self._frame_index + 1) % len(self._media.frames)
        self._update_media_frame()
        self._timer.start(self._current_frame_delay())

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._update_media_frame()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            pos = event.position().toPoint()
            if pos.x() >= self.width() - self.resize_margin and pos.y() >= self.height() - self.resize_margin:
                self._resizing = True
                self._resize_start_size = (self.width(), self.height())
                self._resize_start_pos = event.globalPosition().toPoint()
                self.setCursor(Qt.SizeFDiagCursor)
                return
            self.drag_start = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self._dragging = True
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._resizing and self._resize_start_size is not None:
            delta = event.globalPosition().toPoint() - self._resize_start_pos
            new_w = max(80, self._resize_start_size[0] + int(delta.x()))
            new_h = max(80, self._resize_start_size[1] + int(delta.y()))
            self.set_size(new_w, new_h)
            return
        if self._dragging and not self.click_through:
            delta = event.globalPosition().toPoint() - self.drag_start
            self.move(delta)
            return
        if not self.click_through:
            pos = event.position().toPoint()
            if pos.x() >= self.width() - self.resize_margin and pos.y() >= self.height() - self.resize_margin:
                self.setCursor(Qt.SizeFDiagCursor)
            else:
                self.setCursor(Qt.ArrowCursor)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._dragging = False
        self._resizing = False
        self._resize_start_size = None
        self._resize_start_pos = None
        self.setCursor(Qt.ArrowCursor)
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Delete:
            self.close()
        super().keyPressEvent(event)
