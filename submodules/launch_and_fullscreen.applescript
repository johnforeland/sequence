-- Activates the app, positions window 1, then fullscreens window 1.
-- For multi-window apps, the caller is expected to invoke
-- ensure_fullscreen.applescript in a loop to handle remaining windows.
-- Usage: osascript launch_and_fullscreen.applescript <app_bundle> <process_name> <pos_x> <pos_y> <activate_delay> <move_delay>
on run argv
    set appBundle to item 1 of argv
    set procName to item 2 of argv
    set posX to (item 3 of argv) as integer
    set posY to (item 4 of argv) as integer
    set activateDelay to (item 5 of argv) as real
    set moveDelay to (item 6 of argv) as real

    tell application appBundle to activate
    delay activateDelay
    tell application "System Events"
        tell process procName
            try
                set position of window 1 to {posX, posY}
            end try
        end tell
    end tell
    delay moveDelay
    tell application "System Events"
        tell process procName
            try
                set value of attribute "AXFullScreen" of window 1 to true
            end try
        end tell
    end tell
end run
