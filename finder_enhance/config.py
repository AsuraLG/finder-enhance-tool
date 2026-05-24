import json
import os
from typing import Any

CONFIG_DIR = os.path.expanduser("~/.config/finder-enhance")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
TEMPLATE_DIR = os.path.join(CONFIG_DIR, "templates")
SERVICES_DIR = os.path.expanduser("~/Library/Services")

FEATURES = ["copy-path", "open-terminal", "new-file"]

FEATURE_DISPLAY_NAMES = {
    "copy-path": "复制路径",
    "open-terminal": "在终端打开",
    "new-file": "新建文件",
}

DEFAULT_CONFIG: dict[str, Any] = {
    "features": {
        "copy-path": True,
        "open-terminal": True,
        "new-file": True,
    },
    "terminal": "Terminal",
    "template_dir": TEMPLATE_DIR,
}


def ensure_dirs() -> None:
    os.makedirs(CONFIG_DIR, exist_ok=True)
    os.makedirs(TEMPLATE_DIR, exist_ok=True)
    os.makedirs(SERVICES_DIR, exist_ok=True)


def load() -> dict[str, Any]:
    if not os.path.exists(CONFIG_FILE):
        return json.loads(json.dumps(DEFAULT_CONFIG))
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save(config: dict[str, Any]) -> None:
    ensure_dirs()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
