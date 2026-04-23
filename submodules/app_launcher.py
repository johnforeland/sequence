import subprocess

from submodules.process_helpers import is_process_running
from submodules.utils import log_info, log_ok


def launch_all(apps):
    """Launch all apps that aren't already running and have open_if_closed=true."""
    for app in apps:
        proc_name = app["process_name"]
        app_bundle = app["app_bundle"]

        if not app.get("open_if_closed", True):
            log_info(app_bundle, "Skipping (open_if_closed=false).")
            continue

        if is_process_running(proc_name):
            log_info(app_bundle, "Already running.")
        else:
            log_info(app_bundle, "Launching...")
            subprocess.Popen(["open", "-a", app_bundle])

    log_ok("Launcher", "All app launch commands fired.")
