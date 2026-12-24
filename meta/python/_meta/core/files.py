"""The project's files: which there are, how a pattern matches them, and whether a path exists."""

import functools
import os
import posixpath
import re
import subprocess
from pathlib import Path

from .runtime import ROOT, scanned


def glob_match(path: str, pattern: str) -> bool:
    return _compiled(pattern).fullmatch(path) is not None


@functools.cache
def _compiled(pattern: str) -> re.Pattern[str]:
    """The expression a pattern stands for, built once: rules match every project file against every pattern."""
    pat = pattern.strip("/")
    if pat.endswith("/**"):  # the directory itself and all below it, its name literal
        return re.compile(re.escape(pat[:-3]) + r"(?:/(?s:.*))?")
    parts = pat.split("/")
    rx = []
    for i, part in enumerate(parts):
        if part == "**":
            rx.append(r".*" if i == len(parts) - 1 else r"(?:.+/)?")
        else:
            seg = "".join(
                "[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c)
                for c in part
            )
            rx.append(seg + ("/" if i < len(parts) - 1 else ""))
    return re.compile("".join(rx))


def project_files() -> list[str]:
    """Tracked and unignored project files relative to ROOT, using `git ls-files` when inside a Git repository."""
    return scanned("files", _scan_files)


def _scan_files() -> list[str]:
    files = None
    if (ROOT / ".git").exists() or subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    ).returncode == 0:
        done = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT,
            capture_output=True,
        )
        if done.returncode == 0:
            raw = done.stdout.decode("utf-8", errors="surrogateescape").split("\0")
            files = sorted(p for p in raw if p and (ROOT / p).is_file())
    if files is None:
        files = []
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = sorted(
                d
                for d in dirnames
                if not d.startswith(".") and d not in ("__pycache__", "node_modules")
            )
            rel_dir = Path(dirpath).relative_to(ROOT)
            for name in sorted(filenames):
                if name.startswith("."):
                    continue
                rel = (rel_dir / name).as_posix() if rel_dir != Path(".") else name
                if (ROOT / rel).is_file():
                    files.append(rel)
    return files


def is_project_file(path: str) -> bool:
    """Whether a word of a command line names a file inside the project."""
    parts = Path(path).parts
    return (
        not Path(path).is_absolute() and ".." not in parts and (ROOT / path).is_file()
    )


def is_project_module(name: str) -> bool:
    """Whether a dotted Python module name is a module or package inside the project."""
    path = name.replace(".", "/")
    return is_project_file(f"{path}.py") or (ROOT / path).is_dir()


def relative_path(filename: str) -> str:
    try:
        return Path(filename).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return filename


def missing_path(path: str) -> list[str]:
    return [] if (ROOT / path).exists() else [f"path does not exist: {path}"]


def file_set() -> set:
    return scanned("file set", lambda: set(project_files()))


def read_source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8", errors="replace")


def join_path(*parts: str) -> str:
    joined = posixpath.normpath(posixpath.join(*parts) or ".")
    return "" if joined == "." else joined


def ancestors(directory: str):
    """The directory and each one above it, the project's root ("") last."""
    while directory:
        yield directory
        directory = posixpath.dirname(directory)
    yield ""
