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
        self.env = dict(
            os.environ,
            PATH=f"{self.folder}:{os.environ['PATH']}",
            OPENAI_API_KEY="unused",
            CODEX_API_KEY="unused",
        )
        self.cli = self.folder / "codex"

    def execute(self, body):
        self.cli.write_text(
            "#!/usr/bin/env python3\nimport sys,os,json,pathlib\n" + body
        )
        self.cli.chmod(0o755)
        return subprocess.run(
            [ROOT / "bench", "codex", self.folder / "study"],
            env=self.env,
            capture_output=True,
            text=True,
        )

    def test_no_api_key_login(self):
        run = self.execute('print("Logged in using an API key")')
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("ChatGPT", run.stderr)
        self.assertFalse((self.folder / "study").exists())

    def test_demo_and_resume(self):
        fake = """
assert not {"OPENAI_API_KEY","CODEX_API_KEY"}.intersection(os.environ)
if sys.argv[1] == 'login':
    print("Logged in using ChatGPT")
    sys.exit()
assert not list(pathlib.Path.cwd().iterdir())
assert '--ephemeral' in sys.argv and 'read-only' in sys.argv
messages = json.loads(sys.stdin.read().split('\\n',1)[1])
packet = json.loads('{'+messages[0]['content'].split('{',1)[1])
out = pathlib.Path(sys.argv[sys.argv.index('--output-last-message')+1])
out.write_text(json.dumps(dict(source=packet['module.py'], complete=False, confidence=0)))
"""
        result = self.execute(fake)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(list(self.folder.glob("study/*/*/*/turn*.json"))), 4)
        self.assertEqual(
            self.execute(
                fake.replace("assert not list", "assert False and list")
            ).returncode,
            0,
        )
