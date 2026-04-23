import time

from submodules.applescript_runner import run_applescript
from submodules.display import move_cursor
from submodules.process_helpers import is_process_running, wait_for_process
from submodules.pyobjc_fullscreen import (
    ensure_fullscreen_all as pyobjc_ensure,
    exit_fullscreen_all as pyobjc_exit,
    fullscreen_window as pyobjc_fullscreen,
)
from submodules.utils import log_info, log_ok


def _parse_osascript_fallback(app):
    """Return (use_osascript_fullscreen, use_osascript_exit) from app config.

    osascript_fallback can be:
      - bool: applies to both fullscreen and exit_fullscreen
      - dict: {"fullscreen": bool, "exit_fullscreen": bool}
    """
    fallback = app.get("osascript_fallback", False)
    if isinstance(fallback, dict):
        return fallback.get("fullscreen", False), fallback.get("exit_fullscreen", False)
    return bool(fallback), bool(fallback)


def _get_display_position(target_display, displays):
    """Return (pos_x, pos_y) for the target display."""
    display = displays[target_display - 1] if target_display <= len(displays) else displays[0]
    return display["x"] + 0, display["y"] + 0


def fullscreen_apps(apps, displays, config):
    """Wait for each app in order, move to correct display, and fullscreen.

    For apps with multi_windows=true, loops until all windows are fullscreened
    (windows on other Spaces only become visible after each fullscreen animation
    completes).
    """
    window_cfg = config["window"]
    fs_cfg = config["fullscreen"]
    mw_cfg = config["multi_window"]

    activate_delay = window_cfg["delay_after_activate"]
    position_delay = window_cfg["delay_after_position"]
    move_delay = window_cfg["delay_after_move"]
    fullscreen_delay = fs_cfg["delay_after_fullscreen"]
    extra_wait = mw_cfg["extra_wait"]
    max_passes = mw_cfg["max_passes"]

    for app in apps:
        proc_name = app["process_name"]
        app_bundle = app["app_bundle"]
        target_display = app["display"]
        multi_windows = app.get("multi_windows", False)
        use_osascript_fs, _ = _parse_osascript_fallback(app)

        # Skip apps that aren't running (e.g. open_if_closed=false and not opened)
        if not is_process_running(proc_name):
            log_info(app_bundle, "Not running — skipping.")
            continue

        pos_x, pos_y = _get_display_position(target_display, displays)

        log_info(app_bundle, f"Waiting for window on display {target_display}...")
        if not wait_for_process(proc_name, app_bundle, config):
            continue

        # Move cursor to target display so window positions correctly
        move_cursor(pos_x, pos_y)

        # Position and fullscreen window 1
        if use_osascript_fs:
            run_applescript(
                "launch_and_fullscreen.applescript",
                app_bundle, proc_name, pos_x, pos_y, activate_delay, move_delay,
            )
        else:
            pyobjc_fullscreen(proc_name, pos_x, pos_y)
        log_ok(app_bundle, f"Fullscreen on display {target_display}. ✓")

        # Extra passes for multi-window apps (e.g. VS Code)
        if multi_windows:
            passes = 0
            result = "fullscreened"
            while result == "fullscreened" and passes < max_passes:
                passes += 1
                log_info(app_bundle, f"Checking for additional windows (pass {passes})...")
                time.sleep(extra_wait)
                if use_osascript_fs:
                    result = run_applescript(
                        "ensure_fullscreen.applescript",
                        app_bundle, proc_name, pos_x, pos_y,
                        activate_delay, position_delay, fullscreen_delay,
                    )
                else:
                    result = pyobjc_ensure(proc_name, pos_x, pos_y)
            log_ok(app_bundle, "All windows fullscreened. ✓")


def exit_fullscreen_all(apps, config):
    """Exit fullscreen for all windows of each running app.

    For apps with multi_windows=true, loops until no fullscreen windows remain,
    since macOS only exposes windows on the active Space per pass.
    """
    window_cfg = config["window"]
    fs_cfg = config["fullscreen"]
    mw_cfg = config["multi_window"]

    activate_delay = window_cfg["delay_after_activate"]
    unfullscreen_delay = fs_cfg["delay_after_unfullscreen"]
    extra_wait = mw_cfg["extra_wait"]
    max_passes = mw_cfg["max_passes"]

    for app in apps:
        proc_name = app["process_name"]
        app_bundle = app["app_bundle"]
        multi_windows = app.get("multi_windows", False)
        _, use_osascript_exit = _parse_osascript_fallback(app)

        if not is_process_running(proc_name):
            log_info(app_bundle, "Not running — skipping.")
            continue

        log_info(app_bundle, "Exiting fullscreen...")
        if use_osascript_exit:
            result = run_applescript(
                "exit_fullscreen.applescript",
                app_bundle, proc_name, activate_delay, unfullscreen_delay,
            )
        else:
            result = pyobjc_exit(proc_name)
        any_exited = result == "exited"

        if multi_windows:
            passes = 1
            while result == "exited" and passes < max_passes:
                log_info(app_bundle, f"Multi-window app — waiting {extra_wait}s for Space transition (pass {passes})...")
                time.sleep(extra_wait)
                if use_osascript_exit:
                    result = run_applescript(
                        "exit_fullscreen.applescript",
                        app_bundle, proc_name, activate_delay, unfullscreen_delay,
                    )
                else:
                    result = pyobjc_exit(proc_name)
                if result == "exited":
                    any_exited = True
                passes += 1

        if any_exited:
            log_ok(app_bundle, "Exited fullscreen. ✓")
        else:
            log_info(app_bundle, "Was not fullscreen.")
