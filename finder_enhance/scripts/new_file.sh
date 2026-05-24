#!/bin/zsh
# 通过模板创建新文件
# 输入: 目录路径作为参数 ($1)

target="$1"

if [ -f "$target" ]; then
    target=$(dirname "$target")
fi

TEMPLATE_DIR="$HOME/.config/finder-enhance/templates"

if [ ! -d "$TEMPLATE_DIR" ] || [ -z "$(ls -A "$TEMPLATE_DIR" 2>/dev/null)" ]; then
    osascript -e "display dialog \"模板目录为空，请先添加模板文件到：\n$TEMPLATE_DIR\" with title \"Finder Enhance\" buttons {\"确定\"} default button 1 with icon caution"
    exit 0
fi

templates=()
for f in "$TEMPLATE_DIR"/*; do
    [ -f "$f" ] && templates+=("$(basename "$f")")
done

if [ ${#templates[@]} -eq 0 ]; then
    osascript -e "display dialog \"模板目录中没有文件\" with title \"Finder Enhance\" buttons {\"确定\"} default button 1 with icon caution"
    exit 0
fi

list_str=""
for t in "${templates[@]}"; do
    if [ -n "$list_str" ]; then
        list_str="$list_str, \"$t\""
    else
        list_str="\"$t\""
    fi
done

chosen=$(osascript -e "choose from list {$list_str} with title \"新建文件\" with prompt \"选择模板：\"")

if [ "$chosen" = "false" ] || [ -z "$chosen" ]; then
    exit 0
fi

ext="${chosen##*.}"
base="未命名"

if [ "$ext" != "$chosen" ]; then
    new_name="$base.$ext"
else
    new_name="$base"
fi

counter=0
final_path="$target/$new_name"
while [ -e "$final_path" ]; do
    counter=$((counter + 1))
    if [ "$ext" != "$chosen" ]; then
        final_path="$target/$base-$counter.$ext"
    else
        final_path="$target/$base-$counter"
    fi
done

cp "$TEMPLATE_DIR/$chosen" "$final_path"

osascript -e "display notification \"已创建: $(basename "$final_path")\" with title \"Finder Enhance\""
