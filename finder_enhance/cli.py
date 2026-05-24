import argparse
import os
import sys

from . import config, workflow


def cmd_enable(args: argparse.Namespace) -> None:
    feature = args.feature
    if feature not in config.FEATURES:
        print(f"未知功能: {feature}")
        print(f"可用功能: {', '.join(config.FEATURES)}")
        sys.exit(1)

    cfg = config.load()
    cfg.setdefault("features", {})[feature] = True
    config.save(cfg)

    workflow.generate_and_install(feature)
    workflow.flush_pbs()

    display = config.FEATURE_DISPLAY_NAMES[feature]
    print(f"✓ 已启用: {display} ({feature})")


def cmd_disable(args: argparse.Namespace) -> None:
    feature = args.feature
    if feature not in config.FEATURES:
        print(f"未知功能: {feature}")
        print(f"可用功能: {', '.join(config.FEATURES)}")
        sys.exit(1)

    cfg = config.load()
    cfg.setdefault("features", {})[feature] = False
    config.save(cfg)

    removed = workflow.uninstall(feature)
    workflow.flush_pbs()

    display = config.FEATURE_DISPLAY_NAMES[feature]
    if removed:
        print(f"✓ 已禁用: {display} ({feature})")
    else:
        print(f"✓ 已禁用: {display} ({feature}) (workflow 未安装)")


def cmd_status(args: argparse.Namespace) -> None:
    cfg = config.load()
    features = cfg.get("features", {})
    terminal = cfg.get("terminal", "Terminal")
    template_dir = cfg.get("template_dir", config.TEMPLATE_DIR)

    print("功能           状态     已安装")
    print("-" * 40)
    for f in config.FEATURES:
        enabled = features.get(f, False)
        installed = workflow.is_installed(f)
        status_str = "启用" if enabled else "禁用"
        install_str = "✓" if installed else "✗"
        display = config.FEATURE_DISPLAY_NAMES[f]
        print(f"{display:<12}   {status_str:<6}   {install_str}")

    print()
    print(f"终端应用: {terminal}")

    template_count = 0
    expanded = os.path.expanduser(template_dir)
    if os.path.isdir(expanded):
        template_count = len([
            f for f in os.listdir(expanded)
            if os.path.isfile(os.path.join(expanded, f))
        ])
    print(f"模板目录: {template_dir} ({template_count} 个模板)")


def cmd_sync(args: argparse.Namespace) -> None:
    cfg = config.load()
    features = cfg.get("features", {})

    installed = 0
    removed = 0

    for f in config.FEATURES:
        enabled = features.get(f, False)
        if enabled:
            workflow.generate_and_install(f)
            installed += 1
        else:
            if workflow.uninstall(f):
                removed += 1

    workflow.flush_pbs()
    print(f"✓ 同步完成: {installed} 个已安装, {removed} 个已卸载")


def cmd_config_terminal(args: argparse.Namespace) -> None:
    terminal = args.app
    cfg = config.load()
    cfg["terminal"] = terminal
    config.save(cfg)
    print(f"✓ 终端应用已设置为: {terminal}")

    if cfg.get("features", {}).get("open-terminal", False):
        workflow.generate_and_install("open-terminal")
        workflow.flush_pbs()
        print("  已重新生成「在终端打开」workflow")


def cmd_config_template_dir(args: argparse.Namespace) -> None:
    cfg = config.load()
    template_dir = cfg.get("template_dir", config.TEMPLATE_DIR)
    expanded = os.path.expanduser(template_dir)
    print(f"模板目录: {expanded}")

    if os.path.isdir(expanded):
        files = [
            f for f in os.listdir(expanded)
            if os.path.isfile(os.path.join(expanded, f))
        ]
        if files:
            print(f"\n模板文件 ({len(files)} 个):")
            for f in sorted(files):
                print(f"  {f}")
        else:
            print("\n目录为空，请添加模板文件")
    else:
        print("\n目录不存在，运行 finder-enhance install 创建")


def cmd_install(args: argparse.Namespace) -> None:
    config.ensure_dirs()
    cfg = config.load()

    for f in config.FEATURES:
        cfg.setdefault("features", {})[f] = True

    config.save(cfg)

    for f in config.FEATURES:
        workflow.generate_and_install(f)
        display = config.FEATURE_DISPLAY_NAMES[f]
        print(f"  ✓ {display}")

    workflow.flush_pbs()

    print()
    print("安装完成！")
    print()
    print("请在 系统设置 → 隐私与安全性 → 扩展 → 访达 中启用以下快速操作:")
    for f in config.FEATURES:
        print(f"  - {config.FEATURE_DISPLAY_NAMES[f]}")
    print()
    print(f"模板目录: {config.TEMPLATE_DIR}")
    print("将模板文件放入此目录即可在「新建文件」中使用")


def cmd_uninstall(args: argparse.Namespace) -> None:
    cfg = config.load()

    for f in config.FEATURES:
        cfg.setdefault("features", {})[f] = False
        workflow.uninstall(f)

    config.save(cfg)
    workflow.flush_pbs()

    print("✓ 所有功能已禁用，workflow 已卸载")
    print("  配置文件和模板目录已保留")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="finder-enhance",
        description="macOS Finder 增强工具 - 管理右键快速操作",
    )
    subparsers = parser.add_subparsers(dest="command")

    p_enable = subparsers.add_parser("enable", help="启用功能")
    p_enable.add_argument("feature", choices=config.FEATURES, help="功能名称")
    p_enable.set_defaults(func=cmd_enable)

    p_disable = subparsers.add_parser("disable", help="禁用功能")
    p_disable.add_argument("feature", choices=config.FEATURES, help="功能名称")
    p_disable.set_defaults(func=cmd_disable)

    p_status = subparsers.add_parser("status", help="显示状态")
    p_status.set_defaults(func=cmd_status)

    p_sync = subparsers.add_parser("sync", help="同步 workflow")
    p_sync.set_defaults(func=cmd_sync)

    p_config = subparsers.add_parser("config", help="配置管理")
    config_sub = p_config.add_subparsers(dest="config_command")

    p_terminal = config_sub.add_parser("terminal", help="设置终端应用")
    p_terminal.add_argument("app", help="终端应用名 (Terminal/iTerm2/Warp)")
    p_terminal.set_defaults(func=cmd_config_terminal)

    p_tpl_dir = config_sub.add_parser("template-dir", help="显示模板目录")
    p_tpl_dir.set_defaults(func=cmd_config_template_dir)

    p_install = subparsers.add_parser("install", help="一键安装所有功能")
    p_install.set_defaults(func=cmd_install)

    p_uninstall = subparsers.add_parser("uninstall", help="一键卸载所有功能")
    p_uninstall.set_defaults(func=cmd_uninstall)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "config" and not getattr(args, "config_command", None):
        p_config.print_help()
        sys.exit(0)

    args.func(args)
