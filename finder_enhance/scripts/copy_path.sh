#!/bin/zsh
# 复制文件/目录路径到剪贴板
# 输入: 文件/目录路径作为参数 ($@)

result=""
for f in "$@"; do
    abs_path=$(cd "$(dirname "$f")" && pwd)/$(basename "$f")
    if [[ "$abs_path" == *" "* ]]; then
        abs_path="\"$abs_path\""
    fi
    if [ -n "$result" ]; then
        result="$result $abs_path"
    else
        result="$abs_path"
    fi
done

osascript -e "set the clipboard to \"$result\""
osascript -e "display notification \"路径已复制到剪贴板\" with title \"Finder Enhance\""
