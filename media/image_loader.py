from __future__ import annotations

from dataclasses import dataclass
from collections import deque
from collections import Counter
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QImage, QPixmap

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = None
    np = None


@dataclass
class AnimatedFrameSet:
    frames: list[QPixmap]
    delays_ms: list[int]
    width: int
    height: int
    is_animated: bool = False


def _ensure_qapp() -> None:
    if QGuiApplication.instance() is None:
        QGuiApplication([])


def _pil_to_qpixmap(image: Image.Image) -> QPixmap:
    _ensure_qapp()
    rgba = image.convert('RGBA')
    qimage = QImage(rgba.tobytes(), rgba.width, rgba.height, QImage.Format_RGBA8888)
    return QPixmap.fromImage(qimage)


def _remove_background_color(frame: Image.Image, tolerance: int = 22) -> Image.Image:
    pixels = list(frame.convert('RGBA').getdata())
    width, height = frame.size
    border_pixels = []
    for x in range(width):
        border_pixels.extend((pixels[x][:3], pixels[(height - 1) * width + x][:3]))
    for y in range(1, height - 1):
        border_pixels.extend((pixels[y * width][:3], pixels[y * width + width - 1][:3]))
    buckets = Counter((r // 16, g // 16, b // 16) for r, g, b in border_pixels)
    dominant_bucket, _ = buckets.most_common(1)[0]
    matching_border = [
        color for color in border_pixels
        if tuple(channel // 16 for channel in color) == dominant_bucket
    ]
    target = tuple(sum(color[index] for color in matching_border) // len(matching_border) for index in range(3))
    tolerance = max(0, min(80, int(tolerance)))
    visited: set[tuple[int, int]] = set()
    pending = deque()

    for x in range(width):
        pending.append((x, 0))
        pending.append((x, height - 1))
    for y in range(height):
        pending.append((0, y))
        pending.append((width - 1, y))

    def matches_background(color: tuple[int, int, int, int]) -> bool:
        distance = sum((color[index] - target[index]) ** 2 for index in range(3)) ** 0.5
        return distance <= tolerance

    while pending:
        x, y = pending.popleft()
        if (x, y) in visited or not (0 <= x < width and 0 <= y < height):
            continue
        visited.add((x, y))
        index = y * width + x
        if not matches_background(pixels[index]):
            continue
        pixels[index] = (0, 0, 0, 0)
        pending.extend(((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))

    rgba = Image.new('RGBA', frame.size)
    rgba.putdata(pixels)
    return rgba


def _remove_background(frame: Image.Image, tolerance: int = 22) -> Image.Image:
    if cv2 is None or np is None or frame.width < 12 or frame.height < 12:
        return _remove_background_color(frame, tolerance)

    try:
        rgba = frame.convert('RGBA')
        rgb = np.array(rgba, dtype=np.uint8)
        bgr = cv2.cvtColor(rgb[:, :, :3], cv2.COLOR_RGB2BGR)
        height, width = bgr.shape[:2]
        mask = np.full((height, width), cv2.GC_PR_BGD, dtype=np.uint8)
        border = max(2, min(width, height) // 24)
        mask[:border, :] = cv2.GC_BGD
        mask[-border:, :] = cv2.GC_BGD
        mask[:, :border] = cv2.GC_BGD
        mask[:, -border:] = cv2.GC_BGD
        center = (width // 2, height // 2)
        axes = (max(2, int(width * 0.42)), max(2, int(height * 0.46)))
        cv2.ellipse(mask, center, axes, 0, 0, 360, cv2.GC_PR_FGD, -1)
        edge_samples = np.concatenate(
            (rgb[:border, :, :3].reshape(-1, 3), rgb[-border:, :, :3].reshape(-1, 3)),
            axis=0,
        )
        background_color = np.median(edge_samples, axis=0)
        color_distance = np.linalg.norm(rgb[:, :, :3].astype(np.float32) - background_color, axis=2)
        protected = np.zeros((height, width), dtype=np.uint8)
        cv2.ellipse(protected, center, axes, 0, 0, 360, 1, -1)
        edge_tolerance = max(8, min(80, int(tolerance)))
        mask[(color_distance <= edge_tolerance) & (protected == 0)] = cv2.GC_BGD
        background_model = np.zeros((1, 65), np.float64)
        foreground_model = np.zeros((1, 65), np.float64)
        cv2.grabCut(
            bgr,
            mask,
            None,
            background_model,
            foreground_model,
            4,
            cv2.GC_INIT_WITH_MASK,
        )
        foreground = (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)
        rgb[:, :, 3] = np.where(foreground, rgb[:, :, 3], 0)
        return Image.fromarray(rgb, mode='RGBA')
    except (cv2.error, ValueError, TypeError):
        return _remove_background_color(frame, tolerance)


def _remove_animated_background(frames: list[Image.Image], tolerance: int = 22) -> list[Image.Image]:
    if len(frames) < 2 or np is None:
        return [_remove_background(frame, tolerance) for frame in frames]

    try:
        rgba_frames = [frame.convert('RGBA') for frame in frames]
        rgb_stack = np.stack([np.array(frame)[:, :, :3] for frame in rgba_frames]).astype(np.float32)
        background = np.median(rgb_stack, axis=0)
        threshold = max(12.0, float(tolerance) * 1.35)
        result: list[Image.Image] = []
        for frame, rgb in zip(rgba_frames, rgb_stack):
            distance = np.linalg.norm(rgb - background, axis=2)
            foreground = (distance > threshold).astype(np.uint8) * 255
            if cv2 is not None:
                kernel = np.ones((3, 3), np.uint8)
                foreground = cv2.morphologyEx(foreground, cv2.MORPH_CLOSE, kernel)
                foreground = cv2.dilate(foreground, kernel, iterations=1)
            grabcut_frame = _remove_background(frame, tolerance)
            grabcut_alpha = np.array(grabcut_frame, dtype=np.uint8)[:, :, 3]
            foreground = np.maximum(foreground, grabcut_alpha)
            pixels = np.array(frame, dtype=np.uint8)
            pixels[:, :, 3] = np.where(foreground > 0, pixels[:, :, 3], 0)
            result.append(Image.fromarray(pixels, mode='RGBA'))
        return result
    except (ValueError, TypeError):
        return [_remove_background(frame, tolerance) for frame in frames]


def load_media_frames(file_path: str | Path, remove_background: bool = False, background_tolerance: int = 22) -> AnimatedFrameSet:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    try:
        with Image.open(path) as image:
            image.load()
            frames: list[QPixmap] = []
            delays_ms: list[int] = []
            if getattr(image, 'is_animated', False):
                pil_frames: list[Image.Image] = []
                for frame_index in range(getattr(image, 'n_frames', 1)):
                    image.seek(frame_index)
                    pil_frames.append(image.copy().convert('RGBA'))
                    delay = getattr(image, 'info', {}).get('duration', 100)
                    delays_ms.append(int(delay))
                if remove_background:
                    pil_frames = _remove_animated_background(pil_frames, background_tolerance)
                for frame_image in pil_frames:
                    frames.append(_pil_to_qpixmap(frame_image))
                width, height = image.size
                return AnimatedFrameSet(frames=frames, delays_ms=delays_ms, width=width, height=height, is_animated=True)

            rgba = image.convert('RGBA')
            if remove_background:
                rgba = _remove_background(rgba, background_tolerance)
            qpixmap = _pil_to_qpixmap(rgba)
            return AnimatedFrameSet(frames=[qpixmap], delays_ms=[100], width=rgba.width, height=rgba.height, is_animated=False)
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError(f"Unsupported or invalid media file: {path}") from exc


def load_image_preview(file_path: str | Path, size: tuple[int, int] | None = None, remove_background: bool = False, background_tolerance: int = 22) -> QPixmap:
    data = load_media_frames(file_path, remove_background=remove_background, background_tolerance=background_tolerance)
    pixmap = data.frames[0]
    if size is not None:
        pixmap = pixmap.scaled(size[0], size[1], Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
    return pixmap
