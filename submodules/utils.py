import copy
import json
from pathlib import Path

# ─── Colors ───────────────────────────────────────────────────────────────────
CLR_OK = "\033[0;32m"
CLR_WARN = "\033[0;33m"
CLR_ERR = "\033[0;31m"
CLR_INFO = "\033[0;36m"
RESET = "\033[0m"

SCRIPT_DIR = Path(__file__).parent.parent


def load_json(filename):
    with open(SCRIPT_DIR / filename) as f:
        return json.load(f)


def _deep_merge(base, override):
    """Recursively merge override into a copy of base."""
    result = copy.deepcopy(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def load_config(mode):
    """Load config.json and return merged config for the given mode.

    Starts with 'shared', then deep-merges the mode-specific section
    ('open_apps' or 'move_apps') on top.
    """
    raw = load_json("config.json")
    base = raw.get("shared", {})
    overrides = raw.get(mode, {})
    return _deep_merge(base, overrides)


def log_ok(app, msg):
    print(f"{CLR_OK}[{app}]{RESET} {msg}")


def log_warn(app, msg):
    print(f"{CLR_WARN}[{app}]{RESET} {msg}")


def log_err(app, msg):
    print(f"{CLR_ERR}[{app}]{RESET} {msg}")


def log_info(app, msg):
    print(f"{CLR_INFO}[{app}]{RESET} {msg}")


def resolve_apps(apps_config, display_count):
    """Resolve app layout into a flat list with display assignments.

    Apps in app_config but missing from the layout are appended to display 1.
    """
    app_config = apps_config["app_config"]
    layouts = apps_config["layouts"]

    def _build_app(key, display_idx):
        return dict(app_config[key], name=key, display=display_idx)

    if display_count >= 2:
        layout_keys = [key for group in layouts["dual_display"] for key in group]
        apps = []
        for display_idx, keys in enumerate(layouts["dual_display"], start=1):
            for key in keys:
                apps.append(_build_app(key, display_idx))
    else:
        layout_keys = layouts["single_display"]
        apps = [_build_app(key, 1) for key in layout_keys]

    # Append any apps in app_config not referenced in the layout
    listed = set(layout_keys)
    for key in app_config:
        if key not in listed:
            apps.append(_build_app(key, 1))

    return apps
