"""Which project files a code file loads, read from its text without running it.

Python and TypeScript or JavaScript are read by the same small rules in both meta-code copies: comments and strings are
set aside first, then the import statements are resolved to files the project has.
"""

import functools
import json
import posixpath
import re

from .files import project_files
from .runtime import ROOT, scanned

_SCRIPT_ENDS = (".ts", ".tsx", ".d.ts", ".js", ".jsx", ".mjs", ".cjs")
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

_JS_TOKEN = re.compile(
    r"""//[^\n]*|/\*[\s\S]*?\*/|"(?:\\[\s\S]|[^"\\\n])*"|'(?:\\[\s\S]|[^'\\\n])*'|[`/{}]"""
)
_JS_TEMPLATE = re.compile(r"(?:\\[\s\S]|\$(?!\{)|[^`\\$])*")
_JS_REGEX = re.compile(r"/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/")
# where a `/` starts a regular expression rather than dividing
_JS_BEFORE_REGEX = re.compile(
    r"(?:^|[(,=:\[!&|?{;+\-*%^~>]|(?<![\w$.])(?:return|typeof|instanceof|case|delete|void|throw|new|in|of|yield|await|else|do))$"
)
_JS_STATIC = re.compile(
    r"""(?<![\w$.])(?:import|export)(?![\w$])[^;"'()=]*?(?<![\w$.])from\s*"(\d+)\""""
)
_JS_BARE = re.compile(r'(?<![\w$.])import\s*"(\d+)"')
_JS_CALL = re.compile(r'(?<![\w$.])(?:require|import)\s*\(\s*"(\d+)"\s*[,)]')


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


def _files() -> set:
    return scanned("file set", lambda: set(project_files()))


def _read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8", errors="replace")


def _join(*parts: str) -> str:
    joined = posixpath.normpath(posixpath.join(*parts) or ".")
    return "" if joined == "." else joined


def _ancestors(directory: str):
    """The directory and each one above it, the project's root ("") last."""
    while directory:
        yield directory
        directory = posixpath.dirname(directory)
    yield ""


def imported(path: str) -> list[str]:
    """The project files a code file loads, sorted; a Python file also loads the packages that contain it."""
    kind = code_files().get(path)
    found: set = set()
    if kind == "python":
        found |= set(_python_imports(path))
        found |= {
            init
            for d in _ancestors(posixpath.dirname(path))
            if (init := _join(d, "__init__.py")) in _files()
        }
    elif kind == "script":
        found |= set(_script_imports(path))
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
    """A path of parts already normal, which needs no `_join`."""
    return "/".join(p for p in parts if p)


def _module_file(base: str) -> str | None:
    files = _files()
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
            part for p in _files() if p.endswith(".py") for part in p[:-3].split("/")
        }

    return scanned("importable", scan)


def _roots(folder: str) -> list[str]:
    """Where an absolute import of a file in `folder` is looked up, nearest first."""

    def scan():
        roots = []
        for above in _ancestors(folder):
            # a directory inside a package is not on the import path
            if not above or _below(above, "__init__.py") not in _files():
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
    code, strings = _strip_python(_read(path))
    for found in _statements(_PY_FROM, code):
        names = tuple(w[0] for n in found[2].strip("()").split(",") if (w := n.split()))
        yield from _python_module(path, found[1], names)
    for found in _statements(_PY_IMPORT, code):
        for item in found[1].split(","):
            if words := item.split():
                yield from _python_module(path, words[0], ())
    for found in _PY_DYNAMIC.finditer(code):
        yield from _python_module(path, strings[int(found[1])], ())


# --- TypeScript and JavaScript --------------------------------------------------------------------------------------


def _strip_script(text: str) -> tuple[str, list[str]]:
    """The code with comments removed, and each string, template and regular expression replaced by a placeholder."""
    out: list[str] = []
    strings: list[str] = []
    depths: list[int] = []  # the braces open inside each `${` of a template
    tail = ""
    pos = 0

    def keep(piece: str):
        nonlocal tail
        out.append(piece)
        if piece.strip():
            tail = (tail + piece).rstrip()[-12:]

    def string(value: str):
        strings.append(value)
        keep(f'"{len(strings) - 1}"')

    def template(start: int, opened: bool) -> int:
        chunk = _JS_TEMPLATE.match(text, start)
        end = chunk.end() if chunk else start
        if text.startswith("${", end):
            depths.append(0)
            keep("(")
            return end + 2
        if opened:
            string(text[start:end])
        else:
            keep('""')
        return end + 1

    while found := _JS_TOKEN.search(text, pos):
        keep(text[pos : found.start()])
        token, pos = found[0], found.end()
        if token.startswith(("//", "/*")):
            out.append(" ")
        elif token[0] in "\"'" and len(token) > 1:
            string(token[1:-1])
        elif token == "`":
            pos = template(pos, True)
        elif token == "/":
            regex = _JS_REGEX.match(text, found.start())
            if regex and _JS_BEFORE_REGEX.search(tail):
                keep("_")
                pos = regex.end()
            else:
                keep(token)
        elif token == "{":
            if depths:
                depths[-1] += 1
            keep(token)
        elif depths and not depths[-1]:
            depths.pop()
            keep(")")
            pos = template(pos, False)
        else:
            if depths:
                depths[-1] -= 1
            keep(token)
    out.append(text[pos:])
    return "".join(out), strings


def _script_imports(path: str):
    code, strings = _strip_script(_read(path))
    for pattern in (_JS_STATIC, _JS_BARE, _JS_CALL):
        for found in pattern.finditer(code):
            yield from _script_module(path, strings[int(found[1])])


def _script_file(base: str) -> list[str]:
    """The files a path without a settled extension means, a JavaScript name standing for its TypeScript source."""
    stem, suffix = posixpath.splitext(base)
    candidates = [base] + [base + end for end in _SCRIPT_ENDS]
    if suffix in (".js", ".jsx", ".mjs", ".cjs"):
        candidates += [stem + end for end in (".ts", ".tsx", ".d.ts")]
    candidates += [_join(base, "index" + end) for end in _SCRIPT_ENDS]
    for candidate in candidates:
        if candidate in _files():
            declared = posixpath.splitext(candidate)[0] + ".d.ts"
            if candidate.endswith((".js", ".mjs", ".cjs")) and declared in _files():
                return [candidate, declared]
            return [candidate]
    return []


def _script_module(path: str, specifier: str) -> list[str]:
    specifier = specifier.partition("?")[0]
    folder = posixpath.dirname(path)
    if specifier in (".", "..") or specifier.startswith(("./", "../")):
        return _script_file(_join(folder, specifier))
    for base, aliases in _aliases(folder):
        matches = []
        for key, targets in aliases.items():
            head, star, end = key.partition("*")
            if not star:
                if specifier == key:
                    matches.append((len(key) + 1, "", targets))
            elif (
                len(specifier) >= len(head) + len(end)
                and specifier.startswith(head)
                and specifier.endswith(end)
            ):
                middle = specifier[len(head) : len(specifier) - len(end)]
                matches.append((len(head), middle, targets))
        if matches:
            _, middle, targets = max(matches, key=lambda m: m[0])
            for root, target in targets:
                if found := _script_file(_join(root, target.replace("*", middle))):
                    return found
        elif base is not None:
            if found := _script_file(_join(base, specifier)):
                return found
    return []


def _jsonc(path: str) -> dict:
    keep_strings = r'("(?:\\.|[^"\\\n])*")'
    text = re.sub(
        keep_strings + r"|//[^\n]*|/\*[\s\S]*?\*/", lambda m: m[1] or "", _read(path)
    )
    text = re.sub(keep_strings + r"|,(?=\s*[}\]])", lambda m: m[1] or "", text)
    try:
        data = json.loads(text)
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def _config(path: str, seen: frozenset) -> tuple:
    """(base directory or None, alias -> [(directory, target)]) of a tsconfig, what it extends included."""
    data = _jsonc(path)
    folder = posixpath.dirname(path)
    base, aliases = None, {}
    extends = data.get("extends")
    for parent in extends if isinstance(extends, list) else [extends]:
        if isinstance(parent, str) and parent.startswith("."):
            target = _join(folder, parent)
            target = target if target in _files() else target + ".json"
            if target in _files() and target not in seen:
                inherited, more = _config(target, seen | {path})
                base = inherited if inherited is not None else base
                aliases.update(more)
    options = data.get("compilerOptions") or {}
    if isinstance(options.get("baseUrl"), str):
        base = _join(folder, options["baseUrl"])
    root = base if base is not None else folder
    for key, targets in (options.get("paths") or {}).items():
        aliases[key] = [(root, t) for t in targets]
    return base, aliases


@functools.cache
def _named_config(name: str) -> bool:
    return name == "jsconfig.json" or (
        name.startswith("tsconfig") and name.endswith(".json")
    )


def _aliases(folder: str) -> list:
    """The configurations of the nearest directory above a file that has any."""

    def scan():
        by_folder: dict = {}
        for p in project_files():
            if _named_config(p.rpartition("/")[2]):
                by_folder.setdefault(posixpath.dirname(p), []).append(p)
        return by_folder

    by_folder = scanned("tsconfig files", scan)
    for above in _ancestors(folder):
        if above in by_folder:
            return scanned(
                ("tsconfig", above),
                lambda: [_config(p, frozenset()) for p in by_folder[above]],
            )
    return []


# --- What a command line runs ---------------------------------------------------------------------------------------


def command_files(line: str) -> list[str]:
    """The project files a command line runs: its program, or what an interpreter is given."""
    words = line.split()
    while words and "=" in words[0]:
        words = words[1:]
    if not words:
        return []
    files = _files()
    if words[0] not in ("python", "python3", "node", "bash"):
        program = _join(words[0])
        return [program] if program in files else []
    for i, word in enumerate(words[1:], 1):
        if word == "-m" and words[0].startswith("python"):
            module = "/".join(words[i + 1 : i + 2]).replace(".", "/")
            for base in (module, _join("src", module)):
                runs = (f"{base}.py", f"{base}/__main__.py")
                if found := [f for f in runs if f in files]:
                    return found
            return []
        if not word.startswith("-") and _join(word) in files:
            return [_join(word)]
    return []
