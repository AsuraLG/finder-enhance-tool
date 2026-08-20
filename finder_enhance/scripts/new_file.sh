#!/bin/zsh
# 通过模板创建新文件
# 输入: 右键选中的文件夹或文件路径作为参数 ($1)
#   文件夹 → 在其内部创建; 文件 → 在其所在目录创建
# 模板约定: 显示名 = 模板文件名去扩展名主干, 新建文件扩展名 = 模板文件扩展名

target="$1"

if [ -z "$target" ]; then
    exit 0
fi

if [ -f "$target" ]; then
    target=$(dirname "$target")
fi

if [ ! -d "$target" ]; then
    osascript -e 'display dialog "无法确定目标目录" with title "Finder Enhance" buttons {"确定"} default button 1 with icon caution'
    exit 0
fi

TEMPLATE_DIR="$HOME/.config/finder-enhance/templates"

# --- 2. 收集模板，按约定拆分显示名与扩展名 ---
# (zsh glob 默认不含点开头的隐藏文件)
display_names=()
template_files=()

if [ -d "$TEMPLATE_DIR" ]; then
    for f in "$TEMPLATE_DIR"/*(N.); do
        base="${f:t}"
        ext="${base##*.}"
        if [ "$ext" = "$base" ] || [ -z "$ext" ]; then
            # 无扩展名（如 Makefile）或以 . 结尾（如 foo.）: 全名即显示名, 新建文件不带扩展名
            display_names+=("$base")
        else
            display_names+=("${base%.*}")
        fi
        template_files+=("$base")
    done
fi

if [ ${#template_files[@]} -eq 0 ]; then
    osascript -e "display dialog \"模板目录为空，请先添加模板文件到：\n$TEMPLATE_DIR\" with title \"Finder Enhance\" buttons {\"确定\"} default button 1 with icon caution"
    exit 0
fi

# --- 3. 选择文件类型 ---
list_str=""
for dn in "${display_names[@]}"; do
    esc="${dn//\\/\\\\}"
    esc="${esc//\"/\\\"}"
    if [ -n "$list_str" ]; then
        list_str="$list_str, \"$esc\""
    else
        list_str="\"$esc\""
    fi
done

chosen=$(osascript -e "choose from list {$list_str} with title \"新建文件\" with prompt \"选择文件类型：\"") || exit 0

if [ "$chosen" = "false" ] || [ -z "$chosen" ]; then
    exit 0
fi

# 由显示名找回对应模板文件
chosen_file=""
for i in $(seq 1 ${#display_names[@]}); do
    if [ "${display_names[$i]}" = "$chosen" ]; then
        chosen_file="${template_files[$i]}"
        break
    fi
done

if [ -z "$chosen_file" ]; then
    exit 0
fi

# --- 4. 输入文件名 ---
answer=$(osascript -e 'display dialog "输入新文件名：" default answer "未命名" with title "新建文件" buttons {"取消", "创建"} default button "创建"') || exit 0

# printf 不解释转义序列, 文件名中的字面 \n \t 等得以原样保留
name=$(printf '%s' "$answer" | sed -n 's/.*text returned:\(.*\)$/\1/p')

if [ -z "$name" ]; then
    name="未命名"
fi

# [[ "$name" != "${name//[[:cntrl:]]/}" ]] 为真表示含控制字符（换行/制表符等）
if [[ "$name" == */* || "$name" == *:* ]] || [[ "$name" != "${name//[[:cntrl:]]/}" ]]; then
    osascript -e 'display dialog "文件名不能包含 / 、 : 或控制字符" with title "Finder Enhance" buttons {"确定"} default button 1 with icon caution'
    exit 0
fi

# --- 5. 计算最终文件名（扩展名来自模板；用户已带同扩展名则不重复追加）---
ext="${chosen_file##*.}"
has_ext=1
if [ "$ext" = "$chosen_file" ]; then
    has_ext=0
fi

if [ "$has_ext" -eq 1 ]; then
    if [[ "$name" == *."$ext" ]]; then
        dedup_base="${name%.$ext}"
    else
        dedup_base="$name"
        name="$name.$ext"
    fi
else
    dedup_base="$name"
fi

# --- 6. 重名自动递增（-1、-2 插在扩展名前）---
final_path="$target/$name"
counter=0
while [ -e "$final_path" ]; do
    counter=$((counter + 1))
    if [ "$has_ext" -eq 1 ]; then
        final_path="$target/$dedup_base-$counter.$ext"
    else
        final_path="$target/$dedup_base-$counter"
    fi
done

# --- 7. 创建并在 Finder 中定位选中 ---
cp "$TEMPLATE_DIR/$chosen_file" "$final_path"

# AppleScript 字符串字面量需转义 \ 和 " , 否则含这些字符的路径会损坏脚本
as_path="${final_path//\\/\\\\}"
as_path="${as_path//\"/\\\"}"
as_name="${final_path:t}"
as_name="${as_name//\\/\\\\}"
as_name="${as_name//\"/\\\"}"

osascript -e "tell application \"Finder\" to reveal (POSIX file \"$as_path\" as alias)" >/dev/null 2>&1
osascript -e "display notification \"已创建: $as_name\" with title \"Finder Enhance\""
