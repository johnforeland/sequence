import time

from AppKit import NSWorkspace

from submodules.utils import log_err


def is_process_running(proc_name):
    """Check if a process is running by matching the executable name.

    `proc_name` is the System Events process name (e.g. "Code", "MSTeams", "Slack"),
    which matches the running app's executable basename.
    """
    for app in NSWorkspace.sharedWorkspace().runningApplications():
        exe = app.executableURL()
        if exe is not None and exe.lastPathComponent() == proc_name:
            return True
        # Fallback: also match localizedName (for apps like Teams whose bundle name differs)
        if app.localizedName() == proc_name:
            return True
    return False


def wait_for_process(proc_name, app_bundle, config):
    """Wait for a process to appear."""
    timeout = config["window"]["wait_for_process_timeout"]

    elapsed = 0.0
    while not is_process_running(proc_name):
        time.sleep(0.5)
        elapsed += 0.5
        if elapsed >= timeout:
            log_err(app_bundle, "Timed out waiting for process.")
            return False

    return True
