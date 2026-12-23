from pathlib import Path
import ast
import os.path
import re
import sys

from .._meta import (
    ROOT,
    DirectoryFileLimit,
    EveryFileIsDocument,
    EveryPathHasPart,
    FileLineLimit,
    GovernanceKind,
    Guide,
    Rule,
    guide_name,
    objects,
    tests_of,
)
from ..architecture import decisions, modules, strategies
from ..requirements.features import engineering, governance, knowledge_system


def _tree(directory: Path) -> dict:
    return {f.relative_to(directory).as_posix(): f.read_bytes() for f in directory.rglob("*.py")}


class CopyIsCurrent(Rule):
    """This project's copy of the meta-code is the meta-code."""

    class_kind = GovernanceKind.KNOWLEDGE

    def check(self):
        same = _tree(ROOT / "knowledge/_meta") == _tree(ROOT / "meta/python/_meta")
        return [] if same else ["knowledge/_meta/ differs from meta/python/_meta/: copy it"]


# A TypeScript import or re-export statement: its clause and the file it names.
_TS_IMPORT = re.compile(r"""^(?:import|export)\b([^;"'=()]*?\bfrom\s*|\s*(?=["']))["']([^"']+)["']""", re.M)
# The only meta-code files that may load modules dynamically: each loads the project's package.
_LOADERS = ("meta/python/_meta/cli.py", "meta/typescript/_meta/cli.ts")


def _imports(path: str, text: str):
    """(imported file, imported names) for each relative import of a meta-code file, function-level ones included."""
    folder = os.path.dirname(path)
    if path.endswith(".py"):
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.ImportFrom) and node.level:
                base = os.path.normpath(os.path.join(folder, *[".."] * (node.level - 1), *(node.module or "").split(".")))
                if (ROOT / f"{base}.py").is_file():
                    yield f"{base}.py", [a.name for a in node.names]
                    continue
                for a in node.names:
                    inner = [f for f in (f"{base}/{a.name}.py", f"{base}/{a.name}/__init__.py") if (ROOT / f).is_file()]
                    yield (inner[0], []) if inner else (f"{base}/__init__.py", [a.name])
    else:
        for clause, target in _TS_IMPORT.findall(text):
            if target.startswith("."):
                yield os.path.normpath(os.path.join(folder, target)), [source for source, _ in _ts_names(clause)]


def _ts_names(clause: str):
    """(name in the imported file, name here) for each name an import clause binds."""
    for part in re.split(r"[{},]", re.sub(r"\bfrom\s*$", "", clause)):
        words = [w for w in part.split() if w != "type"]
        if words:
            yield words[0], words[-1]


def _python_bypasses(text: str, loader: bool):
    """What would let a Python file reach another one without a relative import that the layers are judged by."""
    tree = ast.parse(text)
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level:
            imported |= {a.asname or a.name for a in node.names}
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            modules = [node.module or ""] if isinstance(node, ast.ImportFrom) else [a.name for a in node.names]
            for module in modules:
                if module.split(".")[0] not in sys.stdlib_module_names:
                    yield f"imports {module} absolutely: meta-code imports its own files relatively and otherwise only the standard library"
                elif not loader and module.split(".")[0] in ("importlib", "pkgutil", "runpy"):
                    yield f"imports {module}, which loads modules dynamically"
            if not loader and isinstance(node, ast.ImportFrom) and node.module == "sys" and "modules" in (a.name for a in node.names):
                yield "reads sys.modules"
        elif not loader and isinstance(node, ast.Attribute) and node.attr == "modules" and isinstance(node.value, ast.Name) and node.value.id == "sys":
            yield "reads sys.modules"
        elif not loader and isinstance(node, ast.Name) and node.id == "__import__":
            yield "calls __import__"
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr.startswith("_") and not node.attr.startswith("__"):
            root = node.value
            while isinstance(root, ast.Attribute):
                root = root.value
            if isinstance(root, ast.Name) and root.id in imported:
                yield f"reads the private attribute {root.id}…{node.attr}"


def _typescript_bypasses(text: str, loader: bool):
    """The same for TypeScript."""
    for _, target in _TS_IMPORT.findall(text):
        if not target.startswith("."):
            yield f"imports {target}: meta-code imports only its own files, relatively"
    if not loader and re.search(r"\bimport\s*\(|\brequire\s*\(", text):
        yield "loads modules dynamically"
    names = {here for clause, target in _TS_IMPORT.findall(text) if target.startswith(".") for _, here in _ts_names(clause)}
    for name in sorted(names):
        for attribute in re.findall(rf"""(?<![\w.]){name}[!?]*(?:\.|\[["'])(_\w+)""", text):
            yield f"reads the private attribute {name}…{attribute}"


class MetaImportsFollowLayers(Rule):
    """Every meta-code file belongs to a layer and reaches other files only by relative imports of its own layer or one
    the layer depends on, never through a private name; only the loader files load modules dynamically. It guards against
    drift, not against sabotage."""

    class_kind = GovernanceKind.LAYOUT

    def check(self):
        layers = [o for o in objects() if isinstance(o, modules.Layer)]

        def layer(path):
            return max((o for o in layers if o.owns(path)), key=lambda o: o.owns(path), default=None)

        found = []
        for language, suffix, bypasses in (("python", "py", _python_bypasses), ("typescript", "ts", _typescript_bypasses)):
            for file in sorted((ROOT / "meta" / language / "_meta").rglob(f"*.{suffix}")):
                path = file.relative_to(ROOT).as_posix()
                mine = layer(path)
                if mine is None:
                    found.append(f"{path} belongs to no layer")
                    continue
                text = file.read_text(encoding="utf-8")
                for target, names in _imports(path, text):
                    theirs = layer(target)
                    if theirs is not mine and theirs not in mine.depends_on:
                        found.append(f"{path} imports {target}, whose layer its own layer does not depend on")
                    found += [f"{path} imports the private name {n}" for n in names if n.startswith("_")]
                found += [f"{path} {problem}" for problem in bypasses(text, path in _LOADERS)]
        return found


class RoutesNameEveryGuide(Rule):
    """SKILL.md's routing table and README.md's table name every guide, and nothing else."""

    class_kind = GovernanceKind.KNOWLEDGE

    def check(self):
        expected = {f"guide {guide_name(o)}" for o in objects() if isinstance(o, Guide)}
        found = []
        for page in ("SKILL.md", "README.md"):
            rows = [line for line in (ROOT / page).read_text(encoding="utf-8").splitlines() if line.startswith("|")]
            named = {n for line in rows for n in re.findall(r"`(references/[a-z-]+\.md|guide [a-z_]+)`", line)}
            found += [f"{page} does not route to {f}" for f in sorted(expected - named)]
            found += [f"{page} routes to {f}, which does not exist" for f in sorted(named - expected)]
        return found


class EveryFixtureCaseIsReferenced(Rule):
    """Every fixture case under meta/fixtures/ is named in `tests` on a verifiable claim object, every `tests` entry points to a fixture case, and no expected file is orphaned."""

    class_kind = GovernanceKind.WORKFLOW

    def check(self):
        defined = set()
        found = []
        for cases_file in sorted((ROOT / "meta/fixtures").glob("*/cases")):
            fixture = cases_file.parent.name
            cases = set()
            for line in cases_file.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    case = line.split()[0]
                    cases.add(case)
                    defined.add((fixture, case))
            for expected_dir in sorted(cases_file.parent.glob("expected*")):
                if expected_dir.is_dir():
                    for exp in sorted(expected_dir.glob("*.txt")):
                        if exp.stem not in cases:
                            found.append(f"meta/fixtures/{fixture}/{expected_dir.name}/{exp.name} has no case in cases")
        referenced = set()
        for obj in objects():
            for test in tests_of(obj):
                path, _, name = test.partition("::")
                parts = Path(path).parts
                if len(parts) == 5 and parts[:2] == ("meta", "fixtures") and parts[3] == "expected" and parts[4].endswith(".txt"):
                    referenced.add((parts[2], Path(parts[4]).stem))
                elif len(parts) == 4 and parts[:2] == ("meta", "fixtures") and parts[3] == "cases" and name and (parts[2], name.split()[0]) in defined:
                    referenced.add((parts[2], name.split()[0]))
                else:
                    found.append(f"test {test} does not point to a fixture case under meta/fixtures/")
        for fixture, case in sorted(defined - referenced):
            found.append(f"fixture case {fixture}/{case} is not referenced by any verifiable claim object")
        return found


copy_is_current = CopyIsCurrent(
    summary="knowledge/_meta/ is a byte-for-byte copy of meta/python/_meta/.", because=(decisions.plain_overwrite,)
)
meta_imports_follow_layers = MetaImportsFollowLayers(
    summary="Each meta-code file belongs to one layer, reaches others only by relative imports downward along it, and uses nothing private of them.",
    because=(decisions.layered_meta,),
)
every_path_has_part = EveryPathHasPart(
    summary="Every tracked top-level path belongs to a declared module.", because=(knowledge_system.one_command,)
)
routes_name_every_guide = RoutesNameEveryGuide(
    summary="The routing tables in SKILL.md and README.md name every guide, and nothing else.",
    because=(strategies.routed_guidance, governance.public),
)
every_test_is_referenced = EveryFixtureCaseIsReferenced(
    summary="Every fixture case under meta/fixtures/ is referenced by a verifiable claim object, every `tests` entry points to one, and no expected file is orphaned.",
    because=(engineering.admitted, decisions.fixtures_define),
)
file_lines = FileLineLimit(
    summary="Hand-maintained Python and TypeScript files and meta scripts outside fixtures stay within 500 lines warned and 800 lines maximum unless whitelisted with a reason.",
    because=(engineering.file_lines_guarded, decisions.size_ratchet),
    globs=("**/*.py", "**/*.ts", "meta/test", "meta/update"),
    exclude=("knowledge/_meta/**", "meta/fixtures/**"),
)
directory_entries = DirectoryFileLimit(
    summary="Tracked directories outside fixtures stay within 12 direct entries warned and 20 maximum unless whitelisted with a reason.",
    because=(engineering.directory_entries_guarded, decisions.reasoned_whitelist),
    exclude=("meta/fixtures/**",),
)
every_doc = EveryFileIsDocument(
    summary="Every tracked or unignored Markdown file outside `Generated` is covered by a `Decision`- or `Debt`-backed `Document` or whitelist entry.",
    because=(knowledge_system.unregistered_docs_fail, decisions.default_document_guard),
    whitelist={"meta/fixtures/**": decisions.fixtures_define},
)
