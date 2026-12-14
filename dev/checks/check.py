"""配布文書と保守用ファイルを、作業ツリーまたは index の内容だけで検査する。"""

import hashlib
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

OXC = "bootstrap/languages/typescript/references/oxc/"
SOURCES = {
    "dev/research/sources/AGENTS.original.md": "b9a8f8b114e6a29c4048c09ad75522d87ea1dbfbe4a5e29593ba1c7908126679",
    OXC + "README.md": "3bba6821f3d9a7adc39af0f5bc491046d051556490d4c62acde4190851754074",
    OXC + ".oxlintrc.json": "bf7353306addd8f1330d4b3c1eceff58406cda7478f6f3369380f687b687b2de",
    OXC + ".oxfmtrc.json": "14495e7741dced03ad81d13ee4fe5eea9451c17fbd3644d765fec49ba3653280",
}
ENTRY = "bootstrap/README.md"
INDEX = "bootstrap/index.md"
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
    edges = {}
    for name, (links, _) in docs.items():
        edges[name] = []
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
            if name.startswith("bootstrap/"):
                # 配布先では .bootstrap/ に改名する。いったん外へ出て戻るリンクも壊れる。
                local = posixpath.normpath(
                    posixpath.join(posixpath.dirname(name.removeprefix("bootstrap/")), path)
                )
                require(target.startswith("bootstrap/") and not local.startswith("../"), where)
            if url.fragment:
                require(target in docs and unquote(url.fragment) in docs[target][1], where)
            edges[name].append(target)
    require(
        edges.get(ENTRY, [])[:3] == ["bootstrap/procedure.md", "bootstrap/deliverables.md", INDEX],
        f"{ENTRY}: 手順・完了条件・索引の順に案内する",
    )
    for source, link in [
        (ENTRY, "existing.md"),
        ("bootstrap/procedure.md", "existing.md"),
        ("bootstrap/existing.md", "languages/other.md"),
    ]:
        require(
            f"bootstrap/{link}" in edges.get(source, []),
            f"{source} から {link} への案内が必要",
        )
    for name in sorted(files):
        if not name.startswith("bootstrap/"):
            continue
        require(name.endswith((".md", ".json")), f"配布対象外: {name}")
        if name in {ENTRY, INDEX, "bootstrap/procedure.md", "bootstrap/deliverables.md"}:
            continue
        parent = "bootstrap/languages/typescript/README.md" if name.endswith(".json") else INDEX
        require(name in edges[parent], f"{parent} から探索不能: {name}")


def verify(files: set[str], selected: set[str], full: bool) -> None:
    for name, expected in SOURCES.items():
        require(
            name in files and hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected,
            f"提供原本の変更: {name}",
        )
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
    formatted = sorted(p for p in selected - SOURCES.keys() if p.endswith((".md", ".json")))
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
        # 全無視の .gitignore は git ls-files --exclude-standard から自身も消える。
        for ignore in Path("bootstrap").rglob(".gitignore"):
            raise ValueError(f"配布対象外: {ignore}")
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
