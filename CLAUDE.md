# Finder Enhance Tool

## 项目概述
macOS Finder 增强工具，通过 Quick Action (.workflow) 为访达右键菜单添加实用功能。

## 技术栈
- Python 3.9+（标准库，无第三方依赖）
- Shell (zsh) + osascript
- macOS Automator Quick Action (.workflow)

## 开发环境
- 使用 `uv` 管理虚拟环境
- 执行命令时使用 `.venv/bin/finder-enhance` 或 `.venv/bin/python`
- 不要使用系统 Python（用户 zshrc 有 alias 干扰）

## 项目结构
```
finder_enhance/          # Python 包
├── cli.py               # argparse CLI
├── config.py            # 配置读写 (~/.config/finder-enhance/)
├── workflow.py          # .workflow 生成、安装、卸载
└── scripts/             # Quick Action 内嵌的 shell 脚本 (package data)
    ├── copy_path.sh
    ├── open_terminal.sh
    └── new_file.sh
```

## 构建与测试
```bash
uv venv && uv pip install -e .
.venv/bin/finder-enhance install    # 安装所有 Quick Actions
.venv/bin/finder-enhance status     # 查看状态
.venv/bin/finder-enhance uninstall  # 卸载
```

## Quick Action Workflow 格式要点（macOS 26 验证）
- `document.wflow` 放在 `Contents/`（非 Resources）
- 使用 `presentationMode: 11` 而非 `isQuickAction: true`
- `serviceInputTypeIdentifier: com.apple.Automator.fileSystemObject`
- `BundleIdentifier: com.apple.RunShellScript`（非 com.apple.Automator.RunShellScript）
- 剪贴板操作用 `osascript` 而非 `pbcopy`（Automator 环境限制）
- 安装后需用户在系统设置中手动启用快速操作
- 无输入服务（Info.plist 不写 NSSendFileTypes + inputTypeIdentifier 用 com.apple.Automator.nothing）只能从「服务」菜单触发，**Finder 右键菜单完全不显示**（右键只显示 NSSendFileTypes 匹配当前选中项的服务）——已真机验证，勿再用于需要右键触发的功能
