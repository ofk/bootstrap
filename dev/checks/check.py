"""配布文書と保守用ファイルを、作業ツリーまたは index の内容だけで検査する。"""

import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt

TOOLS = [
    "mise.toml",
    "mise.lock",
    "pyproject.toml",
    "uv.lock",
    "dprint.json",
    ".githooks",
    "dev/checks",
]
MD = MarkdownIt().enable("table")


def git(*args: str) -> set[str]:
    data = subprocess.check_output(["git", *args, "-z"])
    return set(os.fsdecode(data).split("\0")) - {""}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def check_json(name: str, source: str) -> None:
    def reject(value: str):
        raise ValueError(value)

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                reject(key)
            result[key] = value
        return result

    try:
        json.loads(source, parse_constant=reject, object_pairs_hook=unique)
    except ValueError as error:
        raise ValueError(f"{name}: JSON が不正") from error


def document(path: Path) -> tuple[list[str], set[str]]:
    text = path.read_text()
    tokens = MD.parse(text)
    require(bool(tokens) and tokens[0].tag == "h1", f"{path}: 冒頭の見出しが必要")
    headings = set()
    links = []
    for i, token in enumerate(tokens):
        if token.type == "heading_open":
            heading = tokens[i + 1].content.lower()
            headings.add(re.sub(r"[^\w\- ]", "", heading).replace(" ", "-"))
        if token.type == "fence" and token.map:
            last = text.splitlines()[token.map[1] - 1].strip()
            require(
                last.startswith(token.markup) and token.map[1] > token.map[0] + 1,
                f"{path}: fence が閉じていない",
            )
            if token.info.strip() == "json":
                check_json(str(path), token.content)
        for child in token.children or ():
            if child.type in ("link_open", "image"):
                links.append(str(child.attrGet("href" if child.type == "link_open" else "src")))
    return links, headings


def documents(files: set[str]) -> None:
    docs = {p: document(Path(p)) for p in sorted(files) if p.endswith(".md")}
    for name, (links, _) in docs.items():
        for link in links:
            url = urlsplit(link)
            if url.scheme in {"http", "https", "mailto"}:
                continue
            path = unquote(url.path)
            target = (
                posixpath.normpath(posixpath.join(posixpath.dirname(name), path)) if path else name
            )
            where = f"{name} → {link}"
            require(not url.scheme and not url.netloc and target in files, where)
            if url.fragment:
                require(target in docs and unquote(url.fragment) in docs[target][1], where)


def verify(files: set[str], selected: set[str], full: bool) -> None:
    for name in sorted(selected):
        if name.endswith(".json"):
            check_json(name, Path(name).read_text())
    documents(files)
    with TemporaryDirectory() as scan:
        for name in selected:
            target = Path(scan) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(name, target)
        subprocess.run(["gitleaks", "dir", "--no-banner", "--redact", scan], check=True)
    formatted = sorted(p for p in selected if p.endswith((".md", ".json")))
    if formatted:
        subprocess.run(
            [
                "dprint",
                "check",
                "--list-different",
                "--no-gitignore",
                "--config",
                "dprint.json",
                "--",
                *formatted,
            ],
            check=True,
        )
    if full:
        binary = Path(sys.executable).parent
        for command in [
            ["ruff", "check"],
            ["ruff", "format", "--check"],
            ["ty", "check", "--python", sys.executable],
        ]:
            subprocess.run([binary / command[0], *command[1:], "dev/checks"], check=True)
        subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "dev/checks"], check=True
        )


def main(mode: str) -> None:
    staged = mode == "staged"
    paths = git("ls-files", "--cached")
    changed = git("diff", "--cached", "--no-renames", "--name-only")
    extra = git("ls-files", "--others", "--exclude-standard")
    unstaged = git("diff", "--no-renames", "--name-only") | extra
    if staged:
        require(
            not any(p == key or p.startswith(key + "/") for p in unstaged for key in TOOLS),
            "検査基盤の未 stage 差分を分離してください",
        )
    else:
        paths = (paths | extra) - git("ls-files", "--deleted")
        changed |= unstaged
    if mode != "all" and not changed:
        print("変更なし")
        return
    full = mode == "all" or any(
        not (p.startswith(("bootstrap/", "dev/")) and p.endswith((".md", ".json"))) for p in changed
    )
    selected = paths if full else paths & changed
    print(
        f"{mode}: {len(selected)} ファイル + 参照関係" + (" + 全テスト" if full else ""), flush=True
    )
    with TemporaryDirectory() as tmp:
        if staged:
            subprocess.run(["git", "checkout-index", "--all", f"--prefix={tmp}/"], check=True)
            os.chdir(tmp)
        for name in paths:
            path = Path(name)
            require(not path.is_symlink() and path.is_file(), f"通常ファイル以外: {name}")
        verify(paths, selected, full)


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except (ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
