import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from suite import ROOT


class CodexTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.env = dict(os.environ, PATH=f"{self.folder}:{os.environ['PATH']}",
                        OPENAI_API_KEY="unused", CODEX_API_KEY="unused")
        self.cli = self.folder / "codex"

    def execute(self, body):
        self.cli.write_text("#!/usr/bin/env python3\nimport sys,os,json,pathlib\n" + body)
        self.cli.chmod(0o755)
        return subprocess.run([ROOT/"bench", "codex", self.folder/"study"],
                              env=self.env, capture_output=True, text=True)

    def test_no_api_key_login(self):
        run = self.execute('print("Logged in using an API key")')
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("ChatGPT", run.stderr)
        self.assertFalse((self.folder/"study").exists())
