# Finder Enhance Tool

为 macOS 访达添加一系列便利的右键快速操作。

## 功能

| 功能 | 说明 |
|------|------|
| 复制路径 | 右键文件/目录，一键复制绝对路径到剪贴板 |
| 在终端打开 | 右键目录，在配置的终端应用中打开 |
| 新建文件 | 右键选中的文件夹或文件，通过模板快速创建文件 |

## 安装

### 前置要求

- macOS 13+ (Ventura 及以上，已在 macOS 26 验证)
- Python 3.9+
- [uv](https://github.com/astral-sh/uv) (推荐)

### 安装步骤

```bash
# 克隆项目
git clone https://github.com/AsuraLG/finder-enhance-tool.git
cd finder-enhance-tool

# 创建虚拟环境并安装
uv venv
uv pip install -e .

# 一键安装所有快速操作
.venv/bin/finder-enhance install
```

安装后需要在 **系统设置 → 隐私与安全性 → 扩展 → 访达** 中启用对应的快速操作。

## 使用

### CLI 命令

```bash
finder-enhance install              # 一键安装所有功能
finder-enhance uninstall            # 一键卸载所有功能
finder-enhance enable <feature>     # 启用单个功能
finder-enhance disable <feature>    # 禁用单个功能
finder-enhance status               # 查看当前状态
finder-enhance sync                 # 同步 workflow 到最新
finder-enhance config terminal <app>      # 设置终端应用
finder-enhance config template-dir        # 查看模板目录
```

### 功能名称

- `copy-path` — 复制路径
- `open-terminal` — 在终端打开
- `new-file` — 新建文件

### 复制路径

右键选中文件或目录 → 快速操作 → 复制路径

- 单个文件：复制绝对路径
- 路径含空格：自动加双引号
- 多个文件：空格分隔，各自按需加引号

### 在终端打开

右键目录 → 快速操作 → 在终端打开

支持的终端应用：
- Terminal (默认)
- iTerm2
- Warp

切换终端：

```bash
.venv/bin/finder-enhance config terminal iTerm2
```

### 新建文件

右键选中文件夹（在其内部创建）或文件（在其所在目录创建）→ 快速操作 → 新建文件

流程：弹出模板选择对话框 → 输入文件名（默认「未命名」）→ 创建文件，并在访达中定位选中该文件。

**添加模板：** 将文件放入 `~/.config/finder-enhance/templates/` 目录即可。

**模板命名约定：** `<显示名>.<扩展名>`，如 `Markdown 文档.md` 在选择框中显示为「Markdown 文档」，新建文件使用模板的扩展名。以 `.` 开头的隐藏文件不会出现在选择框中。

**命名规则：** 默认文件名为 `未命名.<ext>`，冲突时自动递增为 `未命名-1.<ext>`、`未命名-2.<ext>`...

## 配置

配置文件位于 `~/.config/finder-enhance/config.json`：

```json
{
  "features": {
    "copy-path": true,
    "open-terminal": true,
    "new-file": true
  },
  "terminal": "Terminal"
}
```

## 卸载

```bash
.venv/bin/finder-enhance uninstall
```

这会移除所有已安装的 Quick Action workflow，但保留配置文件和模板目录。

## License

MIT
