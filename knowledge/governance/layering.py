"""The check that the meta-code's imports follow its layers."""

import ast
import os.path
import re
import sys

from .._meta import ROOT, GovernanceKind, Rule, objects
from ..architecture import decisions, modules

# The file a TypeScript import or re-export statement names.
_TS_IMPORT = re.compile(
    r"""^(?:import|export)\b(?:[^;"'=()]*?\bfrom\s*|\s*(?=["']))["']([^"']+)["']""",
    re.M,
)
# The only meta-code files that may load modules dynamically: each loads the project's package.
_LOADERS = ("meta/python/_meta/cli.py", "meta/typescript/_meta/cli.ts")


def _imports(path: str, text: str):
    """The imported file of each relative import of a meta-code file, function-level ones included."""
    folder = os.path.dirname(path)
    if path.endswith(".py"):
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.ImportFrom) and node.level:
                base = os.path.normpath(
                    os.path.join(
                        folder,
                        *[".."] * (node.level - 1),
                        *(node.module or "").split("."),
                    )
                )
                if (ROOT / f"{base}.py").is_file():
                    yield f"{base}.py"
                    continue
                for a in node.names:
                    inner = [
                        f
                        for f in (f"{base}/{a.name}.py", f"{base}/{a.name}/__init__.py")
                        if (ROOT / f).is_file()
                    ]
                    yield inner[0] if inner else f"{base}/__init__.py"
    else:
        for target in _TS_IMPORT.findall(text):
            if target.startswith("."):
                yield os.path.normpath(os.path.join(folder, target))


def _python_bypasses(text: str, loader: bool):
    """What would let a Python file reach another one without a relative import that the layers are judged by."""
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level:
            continue
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            modules = (
                [node.module or ""]
                if isinstance(node, ast.ImportFrom)
                else [a.name for a in node.names]
            )
            for module in modules:
                if module.split(".")[0] not in sys.stdlib_module_names:
                    yield f"imports {module} absolutely: meta-code imports its own files relatively and otherwise only the standard library"
                elif not loader and module.split(".")[0] in (
                    "importlib",
                    "pkgutil",
                    "runpy",
                ):
                    yield f"imports {module}, which loads modules dynamically"
            if (
                not loader
                and isinstance(node, ast.ImportFrom)
                and node.module == "sys"
                and "modules" in (a.name for a in node.names)
            ):
                yield "reads sys.modules"
        elif (
            not loader
            and isinstance(node, ast.Attribute)
            and node.attr == "modules"
            and isinstance(node.value, ast.Name)
            and node.value.id == "sys"
        ):
            yield "reads sys.modules"
        elif not loader and isinstance(node, ast.Name) and node.id == "__import__":
            yield "calls __import__"


def _typescript_bypasses(text: str, loader: bool):
    """The same for TypeScript."""
    for target in _TS_IMPORT.findall(text):
        if not target.startswith("."):
            yield f"imports {target}: meta-code imports only its own files, relatively"
    if not loader and re.search(r"\bimport\s*\(|\brequire\s*\(", text):
        yield "loads modules dynamically"


class MetaImportsFollowLayers(Rule):
    """Every meta-code file belongs to a layer and reaches other files only by relative imports of its own layer or one
    the layer depends on; only the loader files load modules dynamically. It guards against drift, not against sabotage.
    Private names are the type checkers' to refuse: basedpyright's `reportPrivateUsage`, and TypeScript's exports.
    """

    class_kind = GovernanceKind.LAYOUT

    def check(self):
        layers = [o for o in objects() if isinstance(o, modules.Layer)]

        def layer(path):
            return max(
                (o for o in layers if o.owns(path)),
                key=lambda o: o.owns(path),
                default=None,
            )

        found = []
        for language, suffix, bypasses in (
            ("python", "py", _python_bypasses),
            ("typescript", "ts", _typescript_bypasses),
        ):
            for file in sorted(
                (ROOT / "meta" / language / "_meta").rglob(f"*.{suffix}")
            ):
                path = file.relative_to(ROOT).as_posix()
                mine = layer(path)
                if mine is None:
                    found.append(f"{path} belongs to no layer")
                    continue
                text = file.read_text(encoding="utf-8")
                for target in _imports(path, text):
                    theirs = layer(target)
                    if theirs is not mine and theirs not in mine.depends_on:
                        found.append(
                            f"{path} imports {target}, whose layer its own layer does not depend on"
                        )
                found += [
                    f"{path} {problem}" for problem in bypasses(text, path in _LOADERS)
                ]
        return found


meta_imports_follow_layers = MetaImportsFollowLayers(
    summary="Each meta-code file belongs to one layer and reaches others only by relative imports downward along it.",
    because=(decisions.layered_meta,),
    why="An import that climbs to a layer above its own makes a small change load the whole engine, and both languages drift apart.",
)
