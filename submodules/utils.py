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


def log_ok(app, msg):
    print(f"{CLR_OK}[{app}]{RESET} {msg}")


def log_warn(app, msg):
    print(f"{CLR_WARN}[{app}]{RESET} {msg}")


def log_err(app, msg):
    print(f"{CLR_ERR}[{app}]{RESET} {msg}")


def log_info(app, msg):
    print(f"{CLR_INFO}[{app}]{RESET} {msg}")


def resolve_apps(apps_config, display_count):
    """Resolve app layout into a flat list with display assignments."""
    app_config = apps_config["app_config"]
    layouts = apps_config["layouts"]

    if display_count >= 2:
        apps = []
        for display_idx, keys in enumerate(layouts["dual_display"], start=1):
            for key in keys:
                app = dict(app_config[key], name=key, display=display_idx)
                apps.append(app)
        return apps

    return [dict(app_config[key], name=key, display=1) for key in layouts["single_display"]]
