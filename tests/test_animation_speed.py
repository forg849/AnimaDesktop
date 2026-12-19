from PIL import Image
from PySide6.QtWidgets import QApplication

from AnimaDesktop.app.application import AnimaApplication
from AnimaDesktop.desktop.desktop_window import DesktopWindow
from AnimaDesktop.ui.main_window import AnimaMainWindow


def test_playback_speed_adjusts_gif_frame_delay(tmp_path):
    QApplication.instance() or QApplication([])
    path = tmp_path / "animation.gif"
    frames = [Image.new("RGBA", (2, 2), color) for color in ("red", "blue")]
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=[200, 200],
        loop=0,
    )

    window = DesktopWindow("test")
    window.set_media(str(path))
    assert window._timer.interval() == 200

    window.set_playback_speed(2.0)
    assert window._timer.interval() == 100

    window.set_playback_speed(0.5)
    assert window._timer.interval() == 400
    window.close()


def test_ui_adjusts_gif_speed_and_remove_keeps_original_file(tmp_path):
    QApplication.instance() or QApplication([])
    path = tmp_path / "animation.gif"
    frames = [Image.new("RGBA", (2, 2), color) for color in ("red", "blue")]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=200, loop=0)

    runtime = AnimaApplication([])
    window = AnimaMainWindow(runtime)
    try:
        window._add_file_path(str(path))
        obj = runtime.object_manager.get_object(window._selected_object_id)

        assert obj is not None
        assert window.animation_speed_slider.isEnabled()
        window.animation_speed_slider.setValue(200)
        assert obj.playback_speed == 2.0
        assert runtime.window_manager.windows[obj.id]._timer.interval() == 100

        window._remove_selected_object()

        assert runtime.object_manager.get_object(obj.id) is None
        assert obj.id not in runtime.window_manager.windows
        assert path.exists()
    finally:
        window.tray_icon.hide()
        window.close()
        for object_id in list(runtime.window_manager.windows):
            runtime.window_manager.remove_window(object_id)
