from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QPushButton,
    QSpinBox,
    QSlider,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from AnimaDesktop.app.application import AnimaApplication
from AnimaDesktop.media.image_loader import load_image_preview
from AnimaDesktop.ui.settings import SettingsDialog


class AnimaMainWindow(QMainWindow):
    def __init__(self, app_runtime: AnimaApplication) -> None:
        super().__init__()
        self.app_runtime = app_runtime
        self._selected_object_id: str | None = None
        self.setWindowTitle("Anima Desktop")
        self.resize(1100, 680)
        self.setWindowFlag(Qt.FramelessWindowHint, False)

        self._build_tray()
        self._build_ui()

    def _build_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        title = QLabel("Anima Desktop")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #f5f7ff;")
        root.addWidget(title)

        body = QWidget()
        hbox = QHBoxLayout(body)
        hbox.setContentsMargins(0, 0, 0, 0)
        hbox.setSpacing(16)

        library = QWidget()
        library_layout = QVBoxLayout(library)
        library_layout.setContentsMargins(0, 0, 0, 0)
        library_label = QLabel("LIBRARY")
        library_label.setStyleSheet("color: #9aa7c7; font-weight: 600; letter-spacing: 1.5px;")
        library_layout.addWidget(library_label)

        self.library_list = QListWidget()
        self.library_list.addItem(QListWidgetItem("Character 1"))
        self.library_list.addItem(QListWidgetItem("Animation 1"))
        self.library_list.addItem(QListWidgetItem("Work scene"))
        library_layout.addWidget(self.library_list, 1)
        self.library_list.currentItemChanged.connect(self._on_object_selected)

        add_button = QPushButton("+ Add file")
        add_button.clicked.connect(self._on_add_click)
        library_layout.addWidget(add_button)

        self.remove_button = QPushButton("Remove selected")
        self.remove_button.setEnabled(False)
        self.remove_button.setToolTip("Remove from Anima Desktop; keep the original file")
        self.remove_button.clicked.connect(self._remove_selected_object)
        library_layout.addWidget(self.remove_button)

        preview_panel = QWidget()
        preview_panel.setStyleSheet(
            "background: #20273a; border: 1px solid #2d3958; border-radius: 12px;"
        )
        preview_layout = QVBoxLayout(preview_panel)
        preview_layout.setContentsMargins(16, 16, 16, 16)
        preview_label = QLabel("DESKTOP PREVIEW")
        preview_label.setStyleSheet("color: #9aa7c7; font-weight: 600; letter-spacing: 1.5px;")
        preview_layout.addWidget(preview_label)
        self.preview_contents = QLabel("Preview area\nDrag in an image or animation")
        self.preview_contents.setAlignment(Qt.AlignCenter)
        self.preview_contents.setStyleSheet("color: #dce2ff; font-size: 18px; qproperty-alignment: AlignCenter;")
        preview_layout.addWidget(self.preview_contents, 1)

        self.remove_background_check = QCheckBox("Remove background")
        self.remove_background_check.setChecked(False)
        self.remove_background_check.toggled.connect(self._on_background_toggled)
        preview_layout.addWidget(self.remove_background_check)

        tolerance_row = QHBoxLayout()
        tolerance_row.addWidget(QLabel("Background tolerance"))
        self.background_tolerance_slider = QSlider(Qt.Horizontal)
        self.background_tolerance_slider.setRange(0, 80)
        self.background_tolerance_slider.setValue(22)
        self.background_tolerance_slider.setToolTip("Higher values remove more similar colors")
        self.background_tolerance_slider.valueChanged.connect(self._on_tolerance_changed)
        tolerance_row.addWidget(self.background_tolerance_slider, 1)
        self.background_tolerance_value = QLabel("22")
        tolerance_row.addWidget(self.background_tolerance_value)
        preview_layout.addLayout(tolerance_row)

        size_row = QHBoxLayout()
        size_row.addWidget(QLabel("Width"))
        self.width_spin = QSpinBox()
        self.width_spin.setRange(40, 2000)
        self.width_spin.setValue(220)
        size_row.addWidget(self.width_spin)
        size_row.addWidget(QLabel("Height"))
        self.height_spin = QSpinBox()
        self.height_spin.setRange(40, 2000)
        self.height_spin.setValue(220)
        size_row.addWidget(self.height_spin)
        self.resize_button = QPushButton("Apply size")
        self.resize_button.setEnabled(False)
        self.resize_button.setToolTip("Select an added object first")
        self.resize_button.clicked.connect(self._apply_size)
        size_row.addWidget(self.resize_button)
        preview_layout.addLayout(size_row)

        speed_row = QHBoxLayout()
        speed_row.addWidget(QLabel("Animation speed"))
        self.animation_speed_slider = QSlider(Qt.Horizontal)
        self.animation_speed_slider.setRange(25, 400)
        self.animation_speed_slider.setValue(100)
        self.animation_speed_slider.setEnabled(False)
        self.animation_speed_slider.setToolTip("Adjust animated image playback speed")
        self.animation_speed_slider.valueChanged.connect(self._on_animation_speed_changed)
        speed_row.addWidget(self.animation_speed_slider, 1)
        self.animation_speed_value = QLabel("1.00x")
        speed_row.addWidget(self.animation_speed_value)
        preview_layout.addLayout(speed_row)

        settings_button = QPushButton("Settings")
        settings_button.clicked.connect(self._open_settings)
        preview_layout.addWidget(settings_button)

        hbox.addWidget(library, 1)
        hbox.addWidget(preview_panel, 3)
        root.addWidget(body, 1)

        details = QWidget()
        details.setStyleSheet("background: #171d2d; border: 1px solid #2d3958; border-radius: 12px;")
        details_layout = QVBoxLayout(details)
        details_layout.setContentsMargins(16, 16, 16, 16)
        details_label = QLabel("Selected object")
        details_label.setStyleSheet("font-size: 18px; font-weight: 700; color: #edf2ff;")
        details_layout.addWidget(details_label)
        meta = QLabel("X: 0   Y: 0   W: 220   H: 220\nOpacity: 100%")
        meta.setStyleSheet("color: #b9c1d9; font-size: 14px;")
        details_layout.addWidget(meta)
        root.addWidget(details)

    def _build_tray(self) -> None:
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setBrush(QColor('#7c9cff'))
        painter.drawEllipse(4, 4, 24, 24)
        painter.end()

        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QIcon(pixmap))

        self.tray_menu = QMenu(self)
        show_action = QAction("Show", self)
        show_action.triggered.connect(self.show)
        self.tray_menu.addAction(show_action)

        settings_action = QAction("Settings", self)
        settings_action.triggered.connect(self._open_settings)
        self.tray_menu.addAction(settings_action)

        self.tray_icon.setContextMenu(self.tray_menu)
        self.tray_icon.show()

    def _open_settings(self) -> None:
        dialog = SettingsDialog(self.app_runtime.config, self)
        dialog.exec()

    def _add_file_path(self, file_path: str) -> None:
        obj = self.app_runtime.add_image_object(
            file_path,
            remove_background=self.remove_background_check.isChecked(),
            background_tolerance=self.background_tolerance_slider.value(),
        )
        self._selected_object_id = obj.id
        self.resize_button.setEnabled(True)
        self.resize_button.setToolTip("Apply width and height to the selected object")
        self.remove_button.setEnabled(True)
        self.animation_speed_slider.setEnabled(obj.is_animated)
        self.animation_speed_slider.blockSignals(True)
        self.animation_speed_slider.setValue(round(obj.playback_speed * 100))
        self.animation_speed_slider.blockSignals(False)
        self.animation_speed_value.setText(f"{obj.playback_speed:.2f}x")
        item = QListWidgetItem(obj.title)
        item.setData(Qt.UserRole, file_path)
        item.setData(Qt.UserRole + 1, obj.id)
        self.library_list.addItem(item)
        self.library_list.setCurrentItem(item)
        self._update_library_preview(
            file_path,
            self.remove_background_check.isChecked(),
            self.background_tolerance_slider.value(),
        )
        self.preview_contents.setToolTip(f"Loaded: {obj.title}\n{file_path}")
        self.width_spin.setValue(obj.width)
        self.height_spin.setValue(obj.height)
        self.app_runtime.window_manager.update_window(
            obj.id,
            x=obj.position_x,
            y=obj.position_y,
            width=obj.width,
            height=obj.height,
            opacity=obj.opacity,
            click_through=obj.click_through,
        )

    def _on_object_selected(self, current, previous) -> None:
        if current is None:
            self._selected_object_id = None
            self.resize_button.setEnabled(False)
            self.remove_button.setEnabled(False)
            self.animation_speed_slider.setEnabled(False)
            self.animation_speed_value.setText("1.00x")
            return
        object_id = current.data(Qt.UserRole + 1)
        obj = self.app_runtime.object_manager.get_object(object_id)
        if obj is None:
            self._selected_object_id = None
            self.resize_button.setEnabled(False)
            self.remove_button.setEnabled(False)
            self.animation_speed_slider.setEnabled(False)
            self.animation_speed_value.setText("1.00x")
            return
        self._selected_object_id = object_id
        self.resize_button.setEnabled(True)
        self.remove_button.setEnabled(True)
        self.animation_speed_slider.setEnabled(obj.is_animated)
        self.animation_speed_slider.blockSignals(True)
        self.animation_speed_slider.setValue(round(obj.playback_speed * 100))
        self.animation_speed_slider.blockSignals(False)
        self.animation_speed_value.setText(f"{obj.playback_speed:.2f}x")
        self.width_spin.setValue(obj.width)
        self.height_spin.setValue(obj.height)
        self.remove_background_check.blockSignals(True)
        self.remove_background_check.setChecked(obj.remove_background)
        self.remove_background_check.blockSignals(False)
        self.background_tolerance_slider.blockSignals(True)
        self.background_tolerance_slider.setValue(obj.background_tolerance)
        self.background_tolerance_slider.blockSignals(False)
        self.background_tolerance_value.setText(str(obj.background_tolerance))

    def _apply_size(self) -> None:
        if self._selected_object_id is None:
            return
        self.app_runtime.update_image_object(
            self._selected_object_id,
            width=self.width_spin.value(),
            height=self.height_spin.value(),
        )

    def _on_animation_speed_changed(self, value: int) -> None:
        speed = value / 100
        self.animation_speed_value.setText(f"{speed:.2f}x")
        if self._selected_object_id is not None:
            self.app_runtime.update_image_object(self._selected_object_id, playback_speed=speed)

    def _remove_selected_object(self) -> None:
        if self._selected_object_id is None:
            return
        if not self.app_runtime.remove_image_object(self._selected_object_id):
            return
        signals_were_blocked = self.library_list.blockSignals(True)
        row = self.library_list.currentRow()
        if row >= 0:
            self.library_list.takeItem(row)
        self.library_list.setCurrentRow(-1)
        self.library_list.blockSignals(signals_were_blocked)
        self._selected_object_id = None
        self.preview_contents.clear()
        self.preview_contents.setText("Preview area\nDrag in an image or animation")
        self.resize_button.setEnabled(False)
        self.remove_button.setEnabled(False)
        self.animation_speed_slider.setEnabled(False)
        self.animation_speed_value.setText("1.00x")

    def _on_background_toggled(self, enabled: bool) -> None:
        if self._selected_object_id is not None:
            self.app_runtime.update_image_object(
                self._selected_object_id,
                remove_background=enabled,
                background_tolerance=self.background_tolerance_slider.value(),
            )
            item = self.library_list.currentItem()
            if item is not None:
                self._update_library_preview(
                    item.data(Qt.UserRole),
                    enabled,
                    self.background_tolerance_slider.value(),
                )

    def _on_tolerance_changed(self, value: int) -> None:
        self.background_tolerance_value.setText(str(value))
        if self._selected_object_id is not None:
            self.app_runtime.update_image_object(self._selected_object_id, background_tolerance=value)
        if self._selected_object_id is not None and self.remove_background_check.isChecked():
            item = self.library_list.currentItem()
            if item is not None:
                self._update_library_preview(item.data(Qt.UserRole), True, value)

    def _update_library_preview(self, file_path: str, remove_background: bool = False, background_tolerance: int = 22) -> None:
        try:
            pixmap = load_image_preview(
                file_path,
                (180, 180),
                remove_background=remove_background,
                background_tolerance=background_tolerance,
            )
            self.preview_contents.setPixmap(pixmap)
        except Exception:
            self.preview_contents.setText("Preview unavailable")

    def _on_add_click(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Add desktop object",
            "",
            "Images and animations (*.png *.jpg *.jpeg *.webp *.gif *.apng *.bmp *.mp4 *.mov *.avi *.mkv);;All files (*.*)",
        )
        if not file_path:
            return
        self._add_file_path(file_path)

    def dragEnterEvent(self, event) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event) -> None:
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path:
                self._add_file_path(path)
        event.acceptProposedAction()


def build_main_window() -> QMainWindow:
    runtime = AnimaApplication([])
    return AnimaMainWindow(runtime)
