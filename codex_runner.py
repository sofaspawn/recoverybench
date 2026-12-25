"""Use the installed CLI's ChatGPT login for a separate Codex evaluation."""

import json
import os
import subprocess
import tempfile
from pathlib import Path


def account_env():
    env = os.environ.copy()
    for key in (
        "CODEX_API_KEY",
        "OPENAI_API_KEY",
        "BENCH_API_KEY",
        "OPENAI_BASE_URL",
        "CODEX_ACCESS_TOKEN",
        "OPENAI_ORG_ID",
        "OPENAI_PROJECT_ID",
    ):
        env.pop(key, None)
    return env


def check_login():
    status = subprocess.run(
        ["codex", "login", "status"],
        env=account_env(),
        capture_output=True,
        text=True,
        timeout=20,
    )
    if (
        status.returncode
        or "Logged in using ChatGPT" not in status.stdout + status.stderr
    ):
        raise SystemExit(
            "Sign into Codex with ChatGPT first. API-key login is disabled here."
        )


def codex_request(endpoint, model, messages):
    prompt = (
        "Answer the last user turn in the JSON transcript below. "
        "Use only this transcript. Do not use tools. Return the requested JSON only.\n"
        + json.dumps(messages)
    )
    with tempfile.TemporaryDirectory() as folder:
        answer = Path(folder) / "answer.json"
        args = [
            "codex",
            "exec",
            "--ephemeral",
            "--ignore-user-config",
            "--sandbox",
            "read-only",
            "--skip-git-repo-check",
            "-c",
            'forced_login_method="chatgpt"',
            "-c",
            'web_search="disabled"',
            "--disable",
            "shell_tool",
            "--disable",
            "apps",
            "--disable",
            "plugins",
            "--disable",
            "multi_agent",
            "--output-last-message",
            str(answer),
        ]
        if model != "codex-default":
            args.extend(["--model", model])
        subprocess.run(
            [*args, "-"],
            cwd=folder,
            input=prompt,
            text=True,
            env=account_env(),
            stdout=subprocess.DEVNULL,
            check=True,
            timeout=600,
        )
        content = answer.read_text()
    return {"choices": [{"message": {"content": content}}]}
