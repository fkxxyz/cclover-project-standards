"""Which project files a code file loads, read from its text without running it.

Python and TypeScript or JavaScript are read by the same small rules in both meta-code copies: comments and strings are
set aside first, then the import statements are resolved to files the project has.
"""

import posixpath
import re

from .files import ancestors, file_set, join_path, project_files, read_source
from .runtime import ROOT, scanned
from .script import script_imports

_SCRIPT_SUFFIXES = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
_SHEBANG = re.compile(r"#![ \t]*\S*?(?:env(?:[ \t]+-\S+)*[ \t]+)?(python|node|bash)")

_PY_TOKEN = re.compile(
    r"""\#[^\n]*"""
    r"""|\"\"\"[^"\\]*(?:(?:\\[\s\S]|"(?!""))[^"\\]*)*\"\"\""""
    r"""|'''[^'\\]*(?:(?:\\[\s\S]|'(?!''))[^'\\]*)*'''"""
    r"""|"(?:\\[\s\S]|[^"\\\n])*\""""
    r"""|'(?:\\[\s\S]|[^'\\\n])*'"""
)
# each starts with its keyword, which is what lets the search skip to it
_PY_FROM = re.compile(
    r"from(?<!\wfrom)(?!\w)[ \t]*([.\w]+)[ \t]*(?<!\w)import(?!\w)[ \t]*(\([^)]*\)|[^\n;]*)"
)
_PY_IMPORT = re.compile(r"import(?<!\wimport)[ \t]+([.\w][^\n;]*)")
_PY_DYNAMIC = re.compile(r'(?<!\w)(?:import_module|__import__)\s*\(\s*"(\d+)"')


def language(path: str) -> str | None:
    """`python`, `script` (TypeScript or JavaScript) or `bash` for a file whose use is checked, else None."""
    name = path.rpartition("/")[2]
    stem, dot, suffix = name.rpartition(".")
    if dot:
        if suffix == "py":
            return "python"
        return "script" if "." + suffix in _SCRIPT_SUFFIXES else None
    with open(ROOT / path, "rb") as file:
        found = _SHEBANG.match(file.read(128).decode("utf-8", errors="replace"))
    if not found:
        return None
    return {"python": "python", "node": "script", "bash": "bash"}[found[1]]


def code_files() -> dict:
    """Each project file whose use is checked, with its language."""

    def scan():
        return {p: kind for p in project_files() if (kind := language(p))}

    return scanned("code", scan)


def imported(path: str) -> list[str]:
    """The project files a code file loads, sorted; a Python file also loads the packages that contain it."""
    kind = code_files().get(path)
    found: set = set()
    if kind == "python":
        found |= set(_python_imports(path))
        found |= {
            init
            for d in ancestors(posixpath.dirname(path))
            if (init := join_path(d, "__init__.py")) in file_set()
        }
    elif kind == "script":
        found |= set(script_imports(path))
    found.discard(path)
    return sorted(found)


# --- Python ---------------------------------------------------------------------------------------------------------


def _strip_python(text: str) -> tuple[str, list[str]]:
    strings: list[str] = []

    def blank(found):
        token = found[0]
        if token[0] == "#":
            return ""
        quote = 3 if token[:3] in ('"""', "'''") else 1
        strings.append(token[quote:-quote])
        return f'"{len(strings) - 1}"'

    return _PY_TOKEN.sub(blank, text).replace("\\\n", " "), strings


def _below(*parts: str) -> str:
    """A path of parts already normal, which needs no `join_path`."""
    return "/".join(p for p in parts if p)


def _module_file(base: str) -> str | None:
    files = file_set()
    for candidate in (f"{base}.py", _below(base, "__init__.py")):
        if candidate in files:
            return candidate
    return None


def _python_at(base: str, names: tuple) -> list[str]:
    """The module at a base path and those of the names that are its submodules."""
    found = [_module_file(base)] if base else [_module_file("__init__")]
    found += [_module_file(_below(base, n)) for n in names]
    return [f for f in found if f]


def _importable() -> set:
    """Every name a module or package of the project could be imported by, to pass over the others at once."""

    def scan():
        return {
            part for p in file_set() if p.endswith(".py") for part in p[:-3].split("/")
        }

    return scanned("importable", scan)


def _roots(folder: str) -> list[str]:
    """Where an absolute import of a file in `folder` is looked up, nearest first."""

    def scan():
        roots = []
        for above in ancestors(folder):
            # a directory inside a package is not on the import path
            if not above or _below(above, "__init__.py") not in file_set():
                roots.append(above)
            roots.append(_below(above, "src"))
        return roots

    return scanned(("roots", folder), scan)


def _python_module(path: str, dotted: str, names: tuple) -> list[str]:
    """The files an import of `dotted` in `path` reaches, `names` being what a `from` statement takes."""
    level = len(dotted) - len(dotted.lstrip("."))
    parts = [p for p in dotted[level:].split(".") if p]
    folder = posixpath.dirname(path)
    if level:
        for _ in range(level - 1):
            folder = posixpath.dirname(folder)
        return _python_at(_below(folder, *parts), names)

    def search():
        if parts and parts[0] not in _importable():
            return []
        for root in _roots(folder):
            if found := _python_at(_below(root, *parts), names):
                return found
        return []

    return scanned(("module", folder, dotted, names), search)


def _statements(pattern: re.Pattern, code: str):
    """The matches that begin a statement: at the start of a line, or after `;` or `:`."""
    for found in pattern.finditer(code):
        before = code[code.rfind("\n", 0, found.start()) + 1 : found.start()].rstrip()
        if not before or before[-1] in ";:":
            yield found


def _python_imports(path: str):
    code, strings = _strip_python(read_source(path))
    for found in _statements(_PY_FROM, code):
        names = tuple(w[0] for n in found[2].strip("()").split(",") if (w := n.split()))
        yield from _python_module(path, found[1], names)
    for found in _statements(_PY_IMPORT, code):
        for item in found[1].split(","):
            if words := item.split():
                yield from _python_module(path, words[0], ())
    for found in _PY_DYNAMIC.finditer(code):
        yield from _python_module(path, strings[int(found[1])], ())


# --- What a command line runs ---------------------------------------------------------------------------------------


def command_files(line: str) -> list[str]:
    """The project files a command line runs: its program, or what an interpreter is given."""
    words = line.split()
    while words and "=" in words[0]:
        words = words[1:]
    if not words:
        return []
    files = file_set()
    if words[0] not in ("python", "python3", "node", "bash"):
        program = join_path(words[0])
        return [program] if program in files else []
    for i, word in enumerate(words[1:], 1):
        if word == "-m" and words[0].startswith("python"):
            module = "/".join(words[i + 1 : i + 2]).replace(".", "/")
            for base in (module, join_path("src", module)):
                runs = (f"{base}.py", f"{base}/__main__.py")
                if found := [f for f in runs if f in files]:
                    return found
            return []
        if not word.startswith("-") and join_path(word) in files:
            return [join_path(word)]
    return []
