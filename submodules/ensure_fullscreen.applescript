-- Activates the app and fullscreens any non-fullscreen standard windows at the given position.
-- Returns "fullscreened" if any windows were fullscreened, "done" otherwise.
-- Usage: osascript ensure_fullscreen.applescript <app_bundle> <process_name> <cursor_x> <cursor_y> <activate_delay> <position_delay> <fullscreen_delay>
on run argv
    set appBundle to item 1 of argv
    set procName to item 2 of argv
    set cursorX to (item 3 of argv) as integer
    set cursorY to (item 4 of argv) as integer
    set activateDelay to (item 5 of argv) as real
    set positionDelay to (item 6 of argv) as real
    set fullscreenDelay to (item 7 of argv) as real
    set didFullscreen to false

    tell application appBundle to activate
    delay activateDelay
    tell application "System Events"
        tell process procName
            repeat with w in windows
                try
                    if value of attribute "AXFullScreen" of w is not true then
                        set position of w to {cursorX, cursorY}
                        delay positionDelay
                        set value of attribute "AXFullScreen" of w to true
                        set didFullscreen to true
                        delay fullscreenDelay
                    end if
                end try
            end repeat
        end tell
    end tell

    if didFullscreen then
        return "fullscreened"
    else
        return "done"
    end if
end run
