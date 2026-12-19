from __future__ import annotations

from AnimaDesktop.app.application import AnimaApplication
from AnimaDesktop.ui.main_window import AnimaMainWindow


def start_application() -> int:
    runtime = AnimaApplication([])
    window = AnimaMainWindow(runtime)
    window.show()
    return runtime.run()
