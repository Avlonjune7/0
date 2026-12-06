import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/codex-worker"


class ScanGuardTest(unittest.TestCase):
    def decision(self, name, request, tool=None):
        payload = {"modelName": "gemini-4-neon-medium", "lastUserInput": request,
                   "toolCall": {"name": name, "args": {"ServerName": "codex-worker_codex-worker", "ToolName": tool}}}
        result = subprocess.run([sys.executable, "-B", str(PLUGIN / "server/scan_guard.py")],
                                input=json.dumps(payload), capture_output=True, text=True, check=True)
        return json.loads(result.stdout)["decision"]

    def test_read_file_has_no_routing_gate(self):
        manifest = json.loads((PLUGIN / "hooks.json").read_text(encoding="utf-8"))
        matcher = manifest["codex-worker-scan"]["PreToolUse"][0]["matcher"]
        self.assertIsNone(re.fullmatch(matcher, "read_file"))
        self.assertIsNotNone(re.fullmatch(matcher, "call_mcp_tool"))
        for request in ("还有哪些页面也一直转圈？", "看看有没有相似的转圈逻辑。", "全仓检查，但只需核对已给出的这两个文件。"):
            self.assertEqual(self.decision("read_file", request), "allow")

    def test_routing_is_advisory_except_explicit_opt_out(self):
        for tool in ("codex_run_task", "codex_run_batch"):
            self.assertEqual(self.decision("call_mcp_tool", "只改这个按钮文案", tool), "allow")
            self.assertEqual(self.decision("call_mcp_tool", "主会话处理按钮文案，另派人复核权限。", tool), "allow")
            self.assertEqual(self.decision("call_mcp_tool", "全站排查，但别用子代理", tool), "deny")
        self.assertEqual(self.decision("call_mcp_tool", "别用子代理", "codex_get_result"), "allow")
