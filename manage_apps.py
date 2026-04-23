#!/usr/bin/env python3
"""Verify apps.json entries and add new apps from installed applications."""

import json
import os
import plistlib
import subprocess
import sys
from pathlib import Path

from submodules.utils import (
    CLR_ERR,
    CLR_INFO,
    CLR_OK,
    CLR_WARN,
    RESET,
    SCRIPT_DIR,
    load_json,
)

APPS_JSON = SCRIPT_DIR / "apps.json"


# ─── Helpers ──────────────────────────────────────────────────────────────────


def find_app_path(app_bundle):
    """Locate an .app bundle on disk via mdfind (Spotlight)."""
    try:
        result = subprocess.run(
            [
                "mdfind",
                f"kMDItemContentType == 'com.apple.application-bundle' && kMDItemDisplayName == '{app_bundle}'",
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )
        for line in result.stdout.strip().splitlines():
            if line.endswith(".app"):
                return line
    except subprocess.TimeoutExpired:
        pass
    return None


def get_executable_name(app_path):
    """Read the CFBundleExecutable from an app's Info.plist."""
    plist_path = os.path.join(app_path, "Contents", "Info.plist")
    if not os.path.exists(plist_path):
        return None
    try:
        with open(plist_path, "rb") as f:
            plist = plistlib.load(f)
        return plist.get("CFBundleExecutable")
    except Exception:
        return None


def get_bundle_name(app_path):
    """Read the CFBundleName / display name from an app's Info.plist."""
    plist_path = os.path.join(app_path, "Contents", "Info.plist")
    if not os.path.exists(plist_path):
        return None
    try:
        with open(plist_path, "rb") as f:
            plist = plistlib.load(f)
        return plist.get("CFBundleName") or plist.get("CFBundleDisplayName")
    except Exception:
        return None


def list_installed_apps():
    """Return a sorted list of (display_name, app_path) for all installed apps."""
    try:
        result = subprocess.run(
            ["mdfind", "kMDItemContentType == 'com.apple.application-bundle'"],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except subprocess.TimeoutExpired:
        return []

    apps = []
    seen = set()
    for line in result.stdout.strip().splitlines():
        if not line.endswith(".app"):
            continue
        name = Path(line).stem
        if name in seen:
            continue
        seen.add(name)
        apps.append((name, line))

    return sorted(apps, key=lambda x: x[0].lower())


# ─── Verify ───────────────────────────────────────────────────────────────────


def verify():
    """Verify every app in apps.json: existence, process_name, app_bundle."""
    apps_config = load_json("apps.json")
    app_config = apps_config["app_config"]
    all_ok = True

    print(f"\n{CLR_INFO}Verifying apps.json …{RESET}\n")

    for key, cfg in app_config.items():
        app_bundle = cfg["app_bundle"]
        process_name = cfg["process_name"]
        app_path = find_app_path(app_bundle)

        if app_path is None:
            # Fallback: try finding by stem name
            app_path = find_app_path(Path(app_bundle).stem)

        if app_path is None:
            print(f"  {CLR_ERR}✗ {key}{RESET}  app not found for app_bundle=\"{app_bundle}\"")
            all_ok = False
            continue

        # Check process_name (CFBundleExecutable)
        actual_exec = get_executable_name(app_path)
        exec_ok = actual_exec == process_name
        # Check app_bundle (directory stem should match)
        actual_bundle = Path(app_path).stem
        bundle_ok = actual_bundle == app_bundle

        if exec_ok and bundle_ok:
            print(f"  {CLR_OK}✓ {key}{RESET}  OK")
        else:
            all_ok = False
            parts = []
            if not exec_ok:
                parts.append(
                    f"process_name: \"{process_name}\" → expected \"{actual_exec}\""
                )
            if not bundle_ok:
                parts.append(
                    f"app_bundle: \"{app_bundle}\" → expected \"{actual_bundle}\""
                )
            print(f"  {CLR_WARN}⚠ {key}{RESET}  {'; '.join(parts)}")

    print()
    if all_ok:
        print(f"{CLR_OK}All entries verified.{RESET}")
    else:
        print(f"{CLR_WARN}Some entries have issues — review above.{RESET}")
    print()


# ─── Add ──────────────────────────────────────────────────────────────────────


def add_apps():
    """List installed apps and let the user pick ones to add to apps.json."""
    apps_config = load_json("apps.json")
    existing_bundles = {
        cfg["app_bundle"] for cfg in apps_config["app_config"].values()
    }

    installed = list_installed_apps()
    if not installed:
        print(f"{CLR_ERR}Could not list installed apps.{RESET}")
        return

    # Filter out already-configured apps
    available = [
        (name, path) for name, path in installed if name not in existing_bundles
    ]

    print(f"\n{CLR_INFO}Installed apps (not yet in apps.json):{RESET}\n")
    for idx, (name, _) in enumerate(available, 1):
        print(f"  {idx:>3}. {name}")

    print(
        f"\n{CLR_INFO}Enter numbers to add (comma-separated), or 'q' to quit:{RESET}"
    )
    raw = input("> ").strip()
    if not raw or raw.lower() == "q":
        return

    indices = []
    for part in raw.split(","):
        part = part.strip()
        if part.isdigit():
            idx = int(part)
            if 1 <= idx <= len(available):
                indices.append(idx - 1)
            else:
                print(f"{CLR_WARN}Skipping out-of-range: {part}{RESET}")
        else:
            print(f"{CLR_WARN}Skipping invalid input: {part}{RESET}")

    if not indices:
        print("Nothing to add.")
        return

    for i in indices:
        name, path = available[i]
        executable = get_executable_name(path) or name
        key = name.lower().replace(" ", "_").replace("-", "_")

        # Avoid key collisions
        base_key = key
        n = 2
        while key in apps_config["app_config"]:
            key = f"{base_key}_{n}"
            n += 1

        entry = {
            "process_name": executable,
            "app_bundle": name,
            "multi_windows": False,
            "open_if_closed": True,
        }

        apps_config["app_config"][key] = entry
        print(f"  {CLR_OK}+ {key}{RESET}  process_name=\"{executable}\"  app_bundle=\"{name}\"")

    with open(APPS_JSON, "w") as f:
        json.dump(apps_config, f, indent=2)
        f.write("\n")

    print(f"\n{CLR_OK}apps.json updated.{RESET}\n")


# ─── Main ─────────────────────────────────────────────────────────────────────


def main():
    if len(sys.argv) < 2:
        print(f"\nUsage: python {sys.argv[0]} <command>\n")
        print("Commands:")
        print("  verify   Check that all apps in apps.json exist and have correct values")
        print("  add      List installed apps and add new entries to apps.json")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "verify":
        verify()
    elif cmd == "add":
        add_apps()
    else:
        print(f"{CLR_ERR}Unknown command: {cmd}{RESET}")
        sys.exit(1)


if __name__ == "__main__":
    main()
