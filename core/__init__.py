"""Core application logic for the desktop companion system."""

from .object_manager import DesktopObject, DesktopObjectManager
from .project_manager import ProjectManager

__all__ = ["DesktopObject", "DesktopObjectManager", "ProjectManager"]
