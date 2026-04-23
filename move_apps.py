#!/usr/bin/env python3

import time

from submodules.display import detect_displays, print_display_layout
from submodules.fullscreen_manager import exit_fullscreen_all, fullscreen_apps
from submodules.utils import load_config, load_json, resolve_apps


# ─── Main ─────────────────────────────────────────────────────────────────────
def main():
    config = load_config("move_apps")
    apps_config = load_json("apps.json")

    # Detect displays
    print("Detecting display layout...")
    displays = detect_displays()
    print_display_layout(displays)

    apps = resolve_apps(apps_config, len(displays))

    # Exit fullscreen for all running apps
    print("Exiting fullscreen for all apps...")
    exit_fullscreen_all(apps, config)

    # Wait for exit-fullscreen animations to finish
    delay = config["fullscreen"]["delay_after_exit"]
    print(f"Waiting {delay}s for animations...")
    time.sleep(delay)

    # Fullscreen each running app in order on the correct display
    print("Fullscreening apps in order...")
    fullscreen_apps(apps, displays, config)

    print("All apps moved.")


if __name__ == "__main__":
    main()
