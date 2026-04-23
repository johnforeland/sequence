"""Fullscreen management via macOS Accessibility API (PyObjC).

Requires Accessibility permissions for the calling process.
Uses AXUIElement API to get/set AXFullScreen and AXPosition on app windows.
"""

import ApplicationServices as AS
from AppKit import NSWorkspace

from submodules.utils import log_err, log_warn


def _check_accessibility():
    """Return True if the current process is trusted for Accessibility."""
    trusted = AS.AXIsProcessTrusted()
    if not trusted:
        log_warn(
            "PyObjC",
            "Accessibility access not granted. "
            "Go to System Settings → Privacy & Security → Accessibility and add this app.",
        )
    return trusted


def _get_pid(proc_name):
    """Find the PID of a running process by executable or localized name."""
    for app in NSWorkspace.sharedWorkspace().runningApplications():
        exe = app.executableURL()
        if exe is not None and exe.lastPathComponent() == proc_name:
            return app.processIdentifier()
        if app.localizedName() == proc_name:
            return app.processIdentifier()
    return None


def _get_windows(pid):
    """Return list of AXUIElement windows for a given PID."""
    app_ref = AS.AXUIElementCreateApplication(pid)
    err, windows = AS.AXUIElementCopyAttributeValue(app_ref, "AXWindows", None)
    if err != 0 or windows is None:
        return []
    return list(windows)


def _is_fullscreen(window):
    """Check if a window has AXFullScreen set to True."""
    err, value = AS.AXUIElementCopyAttributeValue(window, "AXFullScreen", None)
    if err != 0:
        return False
    return bool(value)


def _set_fullscreen(window, value):
    """Set AXFullScreen on a window. Returns True on success."""
    cf_value = AS.kCFBooleanTrue if value else AS.kCFBooleanFalse
    err = AS.AXUIElementSetAttributeValue(window, "AXFullScreen", cf_value)
    return err == 0


def _set_position(window, x, y):
    """Set AXPosition on a window. Returns True on success."""
    point = AS.AXValueCreate(AS.kAXValueTypeCGPoint, (x, y))
    err = AS.AXUIElementSetAttributeValue(window, "AXPosition", point)
    return err == 0


def fullscreen_window(proc_name, pos_x, pos_y):
    """Position and fullscreen window 1 of the given process.

    Equivalent to launch_and_fullscreen.applescript.
    """
    if not _check_accessibility():
        return ""

    pid = _get_pid(proc_name)
    if pid is None:
        log_err("PyObjC", f"Process '{proc_name}' not found.")
        return ""

    windows = _get_windows(pid)
    if not windows:
        log_err("PyObjC", f"No windows found for '{proc_name}'.")
        return ""

    window = windows[0]
    _set_position(window, pos_x, pos_y)
    _set_fullscreen(window, True)
    return "fullscreened"


def ensure_fullscreen_all(proc_name, pos_x, pos_y):
    """Fullscreen any non-fullscreen windows of the given process.

    Equivalent to ensure_fullscreen.applescript.
    Returns "fullscreened" if any were fullscreened, "done" otherwise.
    """
    if not _check_accessibility():
        return "done"

    pid = _get_pid(proc_name)
    if pid is None:
        return "done"

    windows = _get_windows(pid)
    did_fullscreen = False

    for window in windows:
        if not _is_fullscreen(window):
            _set_position(window, pos_x, pos_y)
            _set_fullscreen(window, True)
            did_fullscreen = True

    return "fullscreened" if did_fullscreen else "done"


def exit_fullscreen_all(proc_name):
    """Exit fullscreen for all windows of the given process.

    Equivalent to exit_fullscreen.applescript.
    Returns "exited" if any were exited, "done" otherwise.
    """
    if not _check_accessibility():
        return "done"

    pid = _get_pid(proc_name)
    if pid is None:
        return "done"

    windows = _get_windows(pid)
    did_exit = False

    for window in windows:
        if _is_fullscreen(window):
            _set_fullscreen(window, False)
            did_exit = True

    return "exited" if did_exit else "done"
