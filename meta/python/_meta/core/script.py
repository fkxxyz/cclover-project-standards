"""Which project files a TypeScript or JavaScript file loads: its specifiers, tsconfig aliases and package.json names."""

import functools
import json
import posixpath
import re

from .files import (
    ancestors,
    file_set,
    glob_match,
    join_path,
    project_files,
    read_source,
)
from .runtime import scanned

_SCRIPT_ENDS = (".ts", ".tsx", ".d.ts", ".js", ".jsx", ".mjs", ".cjs")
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


def script_strings(path: str) -> list[str]:
    """Every string of a file, comments aside."""
    return _strip_script(read_source(path))[1]


def script_imports(path: str):
    code, strings = _strip_script(read_source(path))
    for pattern in (_JS_STATIC, _JS_BARE, _JS_CALL):
        for found in pattern.finditer(code):
            yield from _script_module(path, strings[int(found[1])])


def _script_file(base: str) -> list[str]:
    """The files a path without a settled extension means, a JavaScript name standing for its TypeScript source."""
    stem, suffix = posixpath.splitext(base)
    candidates = [base] + [base + end for end in _SCRIPT_ENDS]
    if suffix in (".js", ".jsx", ".mjs", ".cjs"):
        candidates += [stem + end for end in (".ts", ".tsx", ".d.ts")]
    candidates += [join_path(base, "index" + end) for end in _SCRIPT_ENDS]
    for candidate in candidates:
        if candidate in file_set():
            declared = posixpath.splitext(candidate)[0] + ".d.ts"
            if candidate.endswith((".js", ".mjs", ".cjs")) and declared in file_set():
                return [candidate, declared]
            return [candidate]
    return []


def _script_module(path: str, specifier: str) -> list[str]:
    specifier = specifier.partition("?")[0]
    folder = posixpath.dirname(path)
    if specifier in (".", "..") or specifier.startswith(("./", "../")):
        return _script_file(join_path(folder, specifier))
    for base, aliases in _aliases(folder):
        if hit := _matched(specifier, aliases):
            middle, targets = hit
            for root, target in targets:
                if found := _script_file(join_path(root, target.replace("*", middle))):
                    return found
        elif base is not None:
            if found := _script_file(join_path(base, specifier)):
                return found
    if specifier.startswith("#"):
        return _subpath_import(path, specifier)
    return _package_module(path, specifier)


def _matched(specifier: str, table: dict) -> tuple | None:
    """What the longest matching key of a table of aliases, exports or imports gives, and what its `*` stands for."""
    matches = []
    for key, value in table.items():
        head, star, end = key.partition("*")
        if not star:
            if specifier == key:
                matches.append((len(key) + 1, "", value))
        elif (
            len(specifier) >= len(head) + len(end)
            and specifier.startswith(head)
            and specifier.endswith(end)
        ):
            middle = specifier[len(head) : len(specifier) - len(end)]
            matches.append((len(head), middle, value))
    return max(matches, key=lambda m: m[0])[1:] if matches else None


# --- package.json ---------------------------------------------------------------------------------------------------


def _manifest(folder: str) -> dict | None:
    path = join_path(folder, "package.json")
    if path not in file_set():
        return None
    return scanned(("manifest", folder), lambda: _jsonc(path))


def _leaves(value):
    """Every target an entry of `exports` or `imports` names, under whichever condition."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, (list, dict)):
        for item in value.values() if isinstance(value, dict) else value:
            yield from _leaves(item)


def _subpath_import(path: str, specifier: str) -> list[str]:
    """A `#` import, which the nearest package.json above the file resolves."""
    for above in ancestors(posixpath.dirname(path)):
        if (manifest := _manifest(above)) is None:
            continue
        hit = _matched(specifier, manifest.get("imports") or {})
        found: list[str] = []
        for written in _leaves(hit[1]) if hit else ():
            target = written.replace("*", hit[0] if hit else "")
            if target.startswith("./"):
                found += _script_file(join_path(above, target))
            elif not target.startswith("#"):
                found += _script_module(path, target)
        return found
    return []


def _package_module(path: str, specifier: str) -> list[str]:
    """The files of a workspace package that an import by its name loads."""
    parts = specifier.split("/")
    size = 2 if specifier.startswith("@") else 1
    folder = _workspace(posixpath.dirname(path)).get("/".join(parts[:size]))
    if folder is None:
        return []
    manifest = _manifest(folder) or {}
    subpath = "/".join(parts[size:])
    exports = manifest.get("exports")
    if exports is None:
        target = subpath or manifest.get("main")
        return _script_file(
            join_path(folder, target if isinstance(target, str) else "index")
        )
    if not (isinstance(exports, dict) and any(k.startswith(".") for k in exports)):
        exports = {".": exports}
    hit = _matched(f"./{subpath}" if subpath else ".", exports)
    if not hit:
        return []
    return [
        found
        for target in _leaves(hit[1])
        for found in _script_file(join_path(folder, target.replace("*", hit[0])))
    ]


def _pnpm_packages(text: str) -> list[str]:
    """The patterns under `packages:` of a pnpm-workspace.yaml, listed one a line or in brackets."""
    patterns: list[str] = []
    inside = False
    for line in text.splitlines():
        line = re.sub(r"(^|\s)#.*", "", line).rstrip()
        if line.startswith("packages:"):
            inside, line = True, line[len("packages:") :]
        elif line and line[0] not in " \t-":
            inside = False
        if inside:
            found = re.findall(r"""'([^']*)'|"([^"]*)"|([^\s,\[\]'"]+)""", line)
            patterns += [p for p in map("".join, found) if p != "-"]
    return patterns


def _workspace_patterns(folder: str) -> list[str]:
    declared = (_manifest(folder) or {}).get("workspaces")
    if isinstance(declared, dict):
        declared = declared.get("packages")
    patterns = (
        [p for p in declared if isinstance(p, str)]
        if isinstance(declared, list)
        else []
    )
    pnpm = join_path(folder, "pnpm-workspace.yaml")
    if pnpm in file_set():
        patterns += _pnpm_packages(read_source(pnpm))
    return patterns


def _workspace(folder: str) -> dict:
    """Name -> directory of each package of the nearest workspace declared above a file."""

    def scan():
        for root in ancestors(folder):
            if patterns := _workspace_patterns(root):
                break
        else:
            return {}
        wanted = [p.removeprefix("./") for p in patterns if not p.startswith("!")]
        unwanted = [p[1:].removeprefix("./") for p in patterns if p.startswith("!")]
        members = {}
        for p in project_files():
            directory, _, name = p.rpartition("/")
            if name != "package.json":
                continue
            if root and directory != root and not directory.startswith(root + "/"):
                continue
            below = directory[len(root) :].lstrip("/")
            if below and (
                not any(glob_match(below, g) for g in wanted)
                or any(glob_match(below, g) for g in unwanted)
            ):
                continue
            if isinstance(named := (_manifest(directory) or {}).get("name"), str):
                members[named] = directory
        return members

    return scanned(("workspace", folder), scan)


def _jsonc(path: str) -> dict:
    keep_strings = r'("(?:\\.|[^"\\\n])*")'
    text = re.sub(
        keep_strings + r"|//[^\n]*|/\*[\s\S]*?\*/",
        lambda m: m[1] or "",
        read_source(path),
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
            target = join_path(folder, parent)
            target = target if target in file_set() else target + ".json"
            if target in file_set() and target not in seen:
                inherited, more = _config(target, seen | {path})
                base = inherited if inherited is not None else base
                aliases.update(more)
    options = data.get("compilerOptions") or {}
    if isinstance(options.get("baseUrl"), str):
        base = join_path(folder, options["baseUrl"])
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
    for above in ancestors(folder):
        if above in by_folder:
            return scanned(
                ("tsconfig", above),
                lambda: [_config(p, frozenset()) for p in by_folder[above]],
            )
    return []
