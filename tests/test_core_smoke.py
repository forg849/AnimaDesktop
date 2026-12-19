import importlib


def test_object_module_imports():
    app_module = importlib.import_module('AnimaDesktop.core.object_manager')
    assert hasattr(app_module, 'DesktopObjectManager')


def test_project_manager_imports():
    app_module = importlib.import_module('AnimaDesktop.core.project_manager')
    assert hasattr(app_module, 'ProjectManager')
