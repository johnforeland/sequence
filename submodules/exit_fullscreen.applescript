-- Exits fullscreen for all windows of a given process.
-- Returns "done" if no fullscreen windows were found, "exited" if any were exited.
-- Usage: osascript exit_fullscreen.applescript <app_bundle> <process_name> <activate_delay> <unfullscreen_delay>
on run argv
    set appBundle to item 1 of argv
    set procName to item 2 of argv
    set activateDelay to (item 3 of argv) as real
    set unfullscreenDelay to (item 4 of argv) as real
    set didExit to false

    tell application appBundle to activate
    delay activateDelay
    tell application "System Events"
        tell process procName
            repeat with w in windows
                try
                    if value of attribute "AXFullScreen" of w is true then
                        set value of attribute "AXFullScreen" of w to false
                        set didExit to true
                        delay unfullscreenDelay
                    end if
                end try
            end repeat
        end tell
    end tell

    if didExit then
        return "exited"
    else
        return "done"
    end if
end run
