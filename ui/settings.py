from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class SettingsDialog(QDialog):
    def __init__(self, config, parent=None) -> None:
        super().__init__(parent)
        self.config = config
        self.setWindowTitle("Settings")
        self.resize(480, 360)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["dark", "light"])
        self.theme_combo.setCurrentText(config.data.get("theme", "dark"))
        form.addRow("Theme", self.theme_combo)

        self.opacity_edit = QLineEdit(str(config.data.get("default_opacity", 1.0)))
        form.addRow("Default opacity", self.opacity_edit)

        self.volume_edit = QLineEdit(str(config.data.get("default_volume", 1.0)))
        form.addRow("Default volume", self.volume_edit)

        self.start_up = QCheckBox("Start with Windows")
        self.start_up.setChecked(bool(config.data.get("start_with_windows", False)))
        form.addRow("General", self.start_up)

        self.minimize_to_tray = QCheckBox("Minimize to tray")
        self.minimize_to_tray.setChecked(bool(config.data.get("minimize_to_tray", True)))
        form.addRow("", self.minimize_to_tray)

        self.close_to_tray = QCheckBox("Close to tray")
        self.close_to_tray.setChecked(bool(config.data.get("close_to_tray", True)))
        form.addRow("", self.close_to_tray)

        self.click_through = QCheckBox("Desktop click-through")
        self.click_through.setChecked(bool(config.data.get("click_through", False)))
        form.addRow("Desktop", self.click_through)

        self.always_on_top = QCheckBox("Always on top")
        self.always_on_top.setChecked(bool(config.data.get("always_on_top", True)))
        form.addRow("", self.always_on_top)

        layout.addLayout(form)

        buttons = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.apply)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)
        layout.addLayout(buttons)

    def apply(self) -> None:
        self.config.data["theme"] = self.theme_combo.currentText()
        self.config.data["default_opacity"] = float(self.opacity_edit.text() or 1.0)
        self.config.data["default_volume"] = float(self.volume_edit.text() or 1.0)
        self.config.data["start_with_windows"] = self.start_up.isChecked()
        self.config.data["minimize_to_tray"] = self.minimize_to_tray.isChecked()
        self.config.data["close_to_tray"] = self.close_to_tray.isChecked()
        self.config.data["click_through"] = self.click_through.isChecked()
        self.config.data["always_on_top"] = self.always_on_top.isChecked()
        self.config.save()
        self.accept()
