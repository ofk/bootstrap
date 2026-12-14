import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path.cwd()


class Checks(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name) / "repo"
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.run_git("init", "-q")

    def run_git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env)

    def copy_docs(self):
        for item in (
            "README.md",
            "AGENTS.md",
            "dprint.json",
            "mise.toml",
            "mise.lock",
            "pyproject.toml",
            "uv.lock",
            "LICENSE",
        ):
            if (ROOT / item).is_file():
                shutil.copy(ROOT / item, self.repo)
        for folder in ("dev",):
            shutil.copytree(
                ROOT / folder, self.repo / folder, ignore=shutil.ignore_patterns("__pycache__")
            )
        self.run_git("add", ".")
        self.run_git(
            "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "初稿"
        )

    def check_changes(self, expected, mode="changed"):
        import sys

        result = subprocess.run(
            [sys.executable, "dev/checks/check.py", mode],
            cwd=self.repo,
            env=self.env,
            text=True,
            capture_output=True,
            check=False,
        )
        report = result.stdout + result.stderr
        self.assertNotIn("ghp_" + "Ab123dEfG" * 4, report)
        if expected:
            self.assertNotEqual(result.returncode, 0, report)
            self.assertIn(expected, report)
        else:
            self.assertEqual(result.returncode, 0, report)

    def test_未追跡の書式を検査し削除先の参照元も検出する(self):
        self.copy_docs()
        old = self.repo / "dev/review-prompt.md"
        old.write_text("# Old   \n")
        self.run_git("add", ".")
        self.run_git(
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "既存の不整形",
        )
        doc = self.repo / "dev/new file.md"
        doc.write_text("# 新規\n")
        self.check_changes(None)
        doc.write_text("# 新規   \n")
        self.check_changes("new file.md")
        doc.unlink()
        old.unlink()
        self.check_changes("review-prompt.md")

    def test_部分stageの両方向(self):
        self.copy_docs()
        doc = self.repo / "dev/new.json"
        doc.write_text("{")
        self.run_git("add", ".")
        doc.write_text("{}\n")
        self.check_changes("new.json", "staged")
        self.run_git("add", ".")
        doc.write_text("{")
        self.check_changes(None, "staged")
        self.assertEqual(doc.read_text(), "{")
        self.assertEqual(self.run_git("show", ":dev/new.json"), b"{}\n")

    def test_秘密を拒否し内容を出力しない(self):
        self.copy_docs()
        secret = "ghp_" + "Ab123dEfG" * 4
        (self.repo / "dev/token.md").write_text("# token\n" + secret)
        self.check_changes("leaks found")

    def test_既存hookと競合する場合は設定を変えない(self):
        setup = ROOT / "dev/checks/install-hook.sh"
        (self.repo / ".githooks").mkdir()
        (self.repo / ".githooks/pre-commit").touch(mode=0o755)
        for kind in ("pre-commit", "pre-push"):
            custom = self.repo / ".git/hooks" / kind
            custom.write_text("#!/bin/sh\nexit 1\n")
            custom.chmod(0o755)
            result = subprocess.run(
                ["sh", setup], cwd=self.repo, env=self.env, check=False, capture_output=True
            )
            self.assertEqual(result.returncode, 1)
            self.assertEqual(
                self.run_git("config", "--local", "--list", "--name-only").count(b"core.hookspath"),
                0,
            )
            custom.unlink()
        self.run_git("config", "core.hooksPath", "custom")
        result = subprocess.run(
            ["sh", setup], cwd=self.repo, env=self.env, check=False, capture_output=True
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.run_git("config", "core.hooksPath"), b"custom\n")

        self.run_git("config", "--unset", "core.hooksPath")
        for _ in range(2):
            subprocess.run(["sh", setup], cwd=self.repo, env=self.env, check=True)
            self.assertEqual(self.run_git("config", "core.hooksPath"), b".githooks\n")
