import os
import plistlib
import shutil
import uuid
from importlib import resources

from . import config


def _uuid() -> str:
    return str(uuid.uuid4()).upper()


def _read_script(name: str) -> str:
    ref = resources.files("finder_enhance.scripts").joinpath(name)
    return ref.read_text(encoding="utf-8")


def _create_info_plist(display_name: str, send_file_types: list[str]) -> dict:
    service = {
        "NSBackgroundColorName": "background",
        "NSIconName": "NSActionTemplate",
        "NSMenuItem": {"default": display_name},
        "NSMessage": "runWorkflowAsService",
    }
    # 无输入服务（如 blank 右键触发的 new-file）不能声明 NSSendFileTypes，
    # 否则 Finder 只在有选中项时才显示该服务
    if send_file_types:
        service["NSSendFileTypes"] = send_file_types
    return {
        "NSServices": [service],
    }


def _create_document_wflow(
    script: str,
    input_type: str,
    input_method: int = 1,
) -> dict:
    input_uuid = _uuid()
    output_uuid = _uuid()
    action_uuid = _uuid()

    accept_type = "com.apple.cocoa.path"

    return {
        "AMApplicationBuild": "534",
        "AMApplicationVersion": "2.10",
        "AMDocumentVersion": "2",
        "actions": [
            {
                "action": {
                    "ActionBundlePath": "/System/Library/Automator/Run Shell Script.action",
                    "ActionName": "Run Shell Script",
                    "ActionParameters": {
                        "COMMAND_STRING": script,
                        "CheckedForUserDefaultShell": True,
                        "inputMethod": input_method,
                        "shell": "/bin/zsh",
                        "source": "",
                    },
                    "AMAccepts": {
                        "Container": "List",
                        "Optional": True,
                        "Types": [accept_type],
                    },
                    "AMActionVersion": "2.0.3",
                    "AMApplication": ["Automator"],
                    "AMParameterProperties": {
                        "COMMAND_STRING": {},
                        "CheckedForUserDefaultShell": {},
                        "inputMethod": {},
                        "shell": {},
                        "source": {},
                    },
                    "AMProvides": {
                        "Container": "List",
                        "Types": ["com.apple.cocoa.string"],
                    },
                    "arguments": {
                        "0": {
                            "default value": 0,
                            "name": "inputMethod",
                            "required": "0",
                            "type": "0",
                            "uuid": "0",
                        },
                        "1": {
                            "default value": False,
                            "name": "CheckedForUserDefaultShell",
                            "required": "0",
                            "type": "0",
                            "uuid": "1",
                        },
                        "2": {
                            "default value": "",
                            "name": "source",
                            "required": "0",
                            "type": "0",
                            "uuid": "2",
                        },
                        "3": {
                            "default value": "",
                            "name": "COMMAND_STRING",
                            "required": "0",
                            "type": "0",
                            "uuid": "3",
                        },
                        "4": {
                            "default value": "/bin/sh",
                            "name": "shell",
                            "required": "0",
                            "type": "0",
                            "uuid": "4",
                        },
                    },
                    "BundleIdentifier": "com.apple.RunShellScript",
                    "CFBundleVersion": "2.0.3",
                    "CanShowSelectedItemsWhenRun": False,
                    "CanShowWhenRun": True,
                    "Category": ["AMCategoryUtilities"],
                    "Class Name": "RunShellScriptAction",
                    "InputUUID": input_uuid,
                    "Keywords": ["Shell", "Script", "Command", "Run", "Unix"],
                    "OutputUUID": output_uuid,
                    "UnlocalizedApplications": ["Automator"],
                    "UUID": action_uuid,
                    "conversionLabel": 0,
                    "isViewVisible": 1,
                    "location": "309.000000:305.000000",
                    "nibPath": "/System/Library/Automator/Run Shell Script.action/Contents/Resources/Base.lproj/main.nib",
                },
                "isViewVisible": 1,
            }
        ],
        "connectors": {},
        "workflowMetaData": {
            "applicationBundleIDsByPath": {},
            "applicationPaths": [],
            "inputTypeIdentifier": input_type,
            "outputTypeIdentifier": "com.apple.Automator.nothing",
            "presentationMode": 11,
            "processesInput": False,
            "serviceInputTypeIdentifier": input_type,
            "serviceOutputTypeIdentifier": "com.apple.Automator.nothing",
            "serviceProcessesInput": False,
            "systemImageName": "NSActionTemplate",
            "useAutomaticInputType": False,
            "workflowTypeIdentifier": "com.apple.Automator.servicesMenu",
        },
    }


FEATURE_CONFIGS = {
    "copy-path": {
        "display_name": "复制路径",
        "script_file": "copy_path.sh",
        "send_file_types": ["public.item"],
        "input_type": "com.apple.Automator.fileSystemObject",
        "input_method": 1,
    },
    "open-terminal": {
        "display_name": "在终端打开",
        "script_file": "open_terminal.sh",
        "send_file_types": ["public.item"],
        "input_type": "com.apple.Automator.fileSystemObject",
        "input_method": 1,
    },
    # 注意: new-file 必须声明接收 public.item 才会出现在 Finder 右键菜单——
    # 无输入服务（无 NSSendFileTypes）只能从「服务」菜单触发，右键里完全不显示
    "new-file": {
        "display_name": "新建文件",
        "script_file": "new_file.sh",
        "send_file_types": ["public.item"],
        "input_type": "com.apple.Automator.fileSystemObject",
        "input_method": 1,
    },
}


def generate_and_install(feature: str) -> str:
    fc = FEATURE_CONFIGS[feature]
    display_name = fc["display_name"]
    workflow_name = f"{display_name}.workflow"
    workflow_dir = os.path.join(config.SERVICES_DIR, workflow_name)
    contents_dir = os.path.join(workflow_dir, "Contents")

    if os.path.exists(workflow_dir):
        shutil.rmtree(workflow_dir)

    os.makedirs(contents_dir, exist_ok=True)

    info_plist = _create_info_plist(display_name, fc["send_file_types"])
    with open(os.path.join(contents_dir, "Info.plist"), "wb") as f:
        plistlib.dump(info_plist, f)

    script = _read_script(fc["script_file"])
    doc = _create_document_wflow(script, fc["input_type"], fc["input_method"])
    with open(os.path.join(contents_dir, "document.wflow"), "wb") as f:
        plistlib.dump(doc, f)

    return workflow_dir


def uninstall(feature: str) -> bool:
    fc = FEATURE_CONFIGS[feature]
    display_name = fc["display_name"]
    workflow_name = f"{display_name}.workflow"
    workflow_dir = os.path.join(config.SERVICES_DIR, workflow_name)

    if os.path.exists(workflow_dir):
        shutil.rmtree(workflow_dir)
        return True
    return False


def is_installed(feature: str) -> bool:
    fc = FEATURE_CONFIGS[feature]
    display_name = fc["display_name"]
    workflow_name = f"{display_name}.workflow"
    workflow_dir = os.path.join(config.SERVICES_DIR, workflow_name)
    return os.path.exists(workflow_dir)


def list_installed() -> list[str]:
    return [f for f in config.FEATURES if is_installed(f)]


def flush_pbs() -> None:
    import subprocess
    subprocess.run(
        ["/System/Library/CoreServices/pbs", "-flush"],
        capture_output=True,
    )
    subprocess.run(
        ["/System/Library/CoreServices/pbs", "-update"],
        capture_output=True,
    )
