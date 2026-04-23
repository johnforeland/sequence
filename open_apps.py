#!/usr/bin/env python3

import argparse
import time

from submodules.app_launcher import launch_all
from submodules.display import detect_displays, print_display_layout
from submodules.fullscreen_manager import fullscreen_apps
from submodules.utils import load_config, load_json, resolve_apps


# ─── Main ─────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Launch and fullscreen apps across displays")
    parser.add_argument("--skipInitWait", action="store_true", help="Skip the initial startup delay")
    args = parser.parse_args()

    config = load_config("open_apps")
    apps_config = load_json("apps.json")

    # Startup delay
    if args.skipInitWait:
        print(f"Skipping initial {config['startup_delay']}s wait (--skipInitWait).")
    else:
        print(f"Waiting {config['startup_delay']}s for desktop to be ready...")
        time.sleep(config["startup_delay"])

    # Detect displays
    print("Detecting display layout...")
    displays = detect_displays()
    print_display_layout(displays)

    apps = resolve_apps(apps_config, len(displays))

    # Launch all apps at once (open -a returns immediately)
    print("Launching all apps...")
    launch_all(apps)

    # Fullscreen each app in order, waiting for each to be ready
    print("Fullscreening apps in order...")
    fullscreen_apps(apps, displays, config)

    print("All apps launched.")


if __name__ == "__main__":
    main()
