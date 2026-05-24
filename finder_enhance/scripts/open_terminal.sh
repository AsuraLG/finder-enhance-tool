#!/bin/zsh
# 在配置的终端应用中打开目录
# 输入: 文件/目录路径作为参数 ($1)

target="$1"

if [ -f "$target" ]; then
    target=$(dirname "$target")
fi

CONFIG_FILE="$HOME/.config/finder-enhance/config.json"
terminal="Terminal"

if [ -f "$CONFIG_FILE" ]; then
    t=$(/usr/bin/python3 -c "import json; print(json.load(open('$CONFIG_FILE')).get('terminal', 'Terminal'))" 2>/dev/null)
    if [ -n "$t" ]; then
        terminal="$t"
    fi
fi

case "$terminal" in
    Terminal|Terminal.app)
        osascript -e "
            tell application \"Terminal\"
                activate
                do script \"cd '${target}'\"
            end tell
        "
        ;;
    iTerm|iTerm2|iTerm.app|iTerm2.app)
        osascript -e "
            tell application \"iTerm\"
                activate
                set newWindow to (create window with default profile)
                tell current session of newWindow
                    write text \"cd '${target}'\"
                end tell
            end tell
        "
        ;;
    Warp|Warp.app)
        osascript -e "
            tell application \"Warp\"
                activate
            end tell
        "
        sleep 0.5
        osascript -e "
            tell application \"System Events\"
                keystroke \"cd '${target}'\"
                key code 36
            end tell
        "
        ;;
    *)
        osascript -e "
            tell application \"$terminal\"
                activate
            end tell
        "
        ;;
esac
