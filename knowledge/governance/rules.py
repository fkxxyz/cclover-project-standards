from pathlib import Path
import ast
import os.path
import re

from .._meta import (
    ROOT,
    Concept,
    Constraint,
    Criterion,
    Decision,
    DirectoryFileLimit,
    EveryFileIsDocument,
    EveryPathHasPart,
    FileLineLimit,
    GovernanceKind,
    Guide,
    Oversize,
    Quality,
    Rule,
    Scenario,
    guide_name,
    objects,
)
from ..architecture import debts, decisions, modules, strategies
from ..requirements.features import engineering, governance, knowledge_system


def _tree(directory: Path) -> dict:
    return {f.relative_to(directory).as_posix(): f.read_bytes() for f in directory.rglob("*.py")}


class CopyIsCurrent(Rule):
    """This project's copy of the meta-code is the meta-code."""

    class_kind = GovernanceKind.KNOWLEDGE

    def check(self):
        same = _tree(ROOT / "knowledge/_meta") == _tree(ROOT / "meta/python/_meta")
        return [] if same else ["knowledge/_meta/ differs from meta/python/_meta/: copy it"]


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
        for target in re.findall(r"""(?:\bfrom\s*|\bimport\s*\(?\s*)["'](\.{1,2}/[^"']+)["']""", text):
            yield os.path.normpath(os.path.join(folder, target)), []


class MetaImportsFollowLayers(Rule):
    """Every meta-code file belongs to a layer, imports only its layer or one the layer depends on, and no underscore name."""

    class_kind = GovernanceKind.LAYOUT

    def check(self):
        layers = [o for o in objects() if isinstance(o, modules.Layer)]

        def layer(path):
            return max((o for o in layers if o.owns(path)), key=lambda o: o.owns(path), default=None)

        found = []
        for language, suffix in (("python", "py"), ("typescript", "ts")):
            for file in sorted((ROOT / "meta" / language / "_meta").rglob(f"*.{suffix}")):
                path = file.relative_to(ROOT).as_posix()
                mine = layer(path)
                if mine is None:
                    found.append(f"{path} belongs to no layer")
                    continue
                for target, names in _imports(path, file.read_text(encoding="utf-8")):
                    theirs = layer(target)
                    if theirs is not mine and theirs not in mine.depends_on:
                        found.append(f"{path} imports {target}, whose layer its own layer does not depend on")
                    found += [f"{path} imports the private name {n}" for n in names if n.startswith("_")]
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
            if isinstance(obj, (Criterion, Quality, Constraint, Scenario, Concept, Decision, Rule)):
                for test in getattr(obj, "tests", ()):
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
    summary="Each meta-code file belongs to one layer, imports only downward along it, and imports no underscore name.",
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
    whitelist={
        "meta/typescript/_meta.ts": Oversize(debts.typescript_unsplit, 4182),
    },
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
