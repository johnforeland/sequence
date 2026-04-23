import Quartz


def detect_displays():
    """Detect active displays and return sorted list (main first, then by x position)."""
    display_ids = Quartz.CGGetActiveDisplayList(10, None, None)[1]
    displays = []

    for did in display_ids:
        bounds = Quartz.CGDisplayBounds(did)
        displays.append({
            "id": did,
            "x": int(bounds.origin.x),
            "y": int(bounds.origin.y),
            "width": int(bounds.size.width),
            "height": int(bounds.size.height),
            "is_main": bool(Quartz.CGDisplayIsMain(did)),
        })

    displays.sort(key=lambda d: (not d["is_main"], d["x"]))
    return displays


def print_display_layout(displays):
    """Print a summary of detected displays."""
    count = len(displays)
    print(f"Detected {count} display(s).")
    for idx, d in enumerate(displays, start=1):
        print(f"Display {idx} — origin: ({d['x']}, {d['y']}), size: {d['width']}x{d['height']}")
    if count >= 2:
        print("Using dual-display layout.")
    else:
        print("No second display detected. Using single-display layout.")


def move_cursor(x, y):
    """Move the mouse cursor to the given screen coordinates."""
    Quartz.CGDisplayMoveCursorToPoint(0, Quartz.CGPoint(x, y))
