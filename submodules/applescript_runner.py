import subprocess
from pathlib import Path

from submodules.utils import log_err

SUBMODULES_DIR = Path(__file__).parent


def run_applescript(script_name, *args):
    """Run an AppleScript file from the submodules directory with the given arguments.

    On failure, logs the error and returns an empty string so callers can continue.
    """
    script_path = SUBMODULES_DIR / script_name
    try:
        result = subprocess.run(
            ["osascript", str(script_path), *[str(a) for a in args]],
            capture_output=True, text=True,
        )
    except Exception as e:
        log_err(script_name, f"Failed to invoke osascript: {e}")
        return ""

    if result.returncode != 0 and result.stderr.strip():
        log_err(script_name, f"AppleScript failed (code {result.returncode}): {result.stderr.strip()}")
        return ""
    return result.stdout.strip()
