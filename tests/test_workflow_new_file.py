"""new-file 服务生成的单元测试（含无输入分支的行为保护）。"""
import unittest

from finder_enhance import workflow


class NewFileNoInputTest(unittest.TestCase):
    def test_info_plist_omits_send_file_types_when_empty(self):
        """无输入服务的 Info.plist 不应包含 NSSendFileTypes。"""
        plist = workflow._create_info_plist("新建文件", [])
        service = plist["NSServices"][0]
        self.assertNotIn("NSSendFileTypes", service)
        self.assertEqual(service["NSMenuItem"]["default"], "新建文件")

    def test_info_plist_keeps_send_file_types_when_present(self):
        """有输入的服务保持原行为（回归保护）。"""
        plist = workflow._create_info_plist("复制路径", ["public.item"])
        self.assertEqual(plist["NSServices"][0]["NSSendFileTypes"], ["public.item"])

    def test_wflow_no_input_identifiers(self):
        """无输入 wflow 的 inputTypeIdentifier 应为 nothing。"""
        doc = workflow._create_document_wflow("echo hi", "com.apple.Automator.nothing")
        meta = doc["workflowMetaData"]
        self.assertEqual(meta["inputTypeIdentifier"], "com.apple.Automator.nothing")
        self.assertEqual(meta["serviceInputTypeIdentifier"], "com.apple.Automator.nothing")

    def test_new_file_feature_config(self):
        """new-file 必须声明 public.item 才能出现在 Finder 右键菜单。"""
        fc = workflow.FEATURE_CONFIGS["new-file"]
        self.assertEqual(fc["input_type"], "com.apple.Automator.fileSystemObject")
        self.assertEqual(fc["send_file_types"], ["public.item"])

    def test_other_features_unchanged(self):
        for name in ("copy-path", "open-terminal"):
            fc = workflow.FEATURE_CONFIGS[name]
            self.assertEqual(fc["input_type"], "com.apple.Automator.fileSystemObject")
            self.assertEqual(fc["send_file_types"], ["public.item"])


if __name__ == "__main__":
    unittest.main()
