from pathlib import Path
import re
import subprocess

from .._meta import ROOT, Concept, Constraint, Criterion, Decision, DirectoryFileLimit, EveryFileIsDocument, FileLineLimit, Guide, Quality, Rule, Scenario, _short, objects
from ..requirements.features import engineering, governance, knowledge_system
from . import decisions, strategies, modules


class CopyIsCurrent(Rule):
    """This project's copy of the meta-code is the meta-code."""

    def check(self):
        same = (ROOT / "knowledge/_meta.py").read_bytes() == (ROOT / "meta/python/_meta.py").read_bytes()
        return [] if same else ["knowledge/_meta.py differs from meta/python/_meta.py: copy it"]


class EveryPathHasPart(Rule):
    """Every tracked top-level path belongs to a part."""

    def check(self):
        tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
        parts = [o for o in objects() if isinstance(o, modules.Part)]
        loose = sorted({t.split("/")[0] for t in tracked if (ROOT / t).exists() and not any(p.owns(t) for p in parts)})
        return [f"no part owns {p}" for p in loose]


class RoutesNameEveryGuide(Rule):
    """SKILL.md's routing table and README.md's table name every guide, and nothing else."""

    def check(self):
        expected = {f"guide {_short(o)}" for o in objects() if isinstance(o, Guide)}
        found = []
        for page in ("SKILL.md", "README.md"):
            rows = [line for line in (ROOT / page).read_text(encoding="utf-8").splitlines() if line.startswith("|")]
            named = {n for line in rows for n in re.findall(r"`(references/[a-z-]+\.md|guide [a-z_]+)`", line)}
            found += [f"{page} does not route to {f}" for f in sorted(expected - named)]
            found += [f"{page} routes to {f}, which does not exist" for f in sorted(named - expected)]
        return found


class EveryFixtureCaseIsReferenced(Rule):
    """Every fixture case under meta/fixtures/ is named in `tests` on a verifiable claim object, every `tests` entry points to a fixture case, and no expected file is orphaned."""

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
    summary="knowledge/_meta.py is a byte-for-byte copy of meta/python/_meta.py.", because=(decisions.plain_overwrite,)
)
every_path_has_part = EveryPathHasPart(
    summary="Every tracked top-level path belongs to exactly one part.", because=(knowledge_system.one_command,)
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
    because=(engineering.file_lines_guarded, decisions.reasoned_whitelist),
    globs=("**/*.py", "**/*.ts", "meta/test", "meta/update"),
    exclude=("knowledge/_meta.py", "meta/fixtures/**"),
    whitelist={
        "meta/python/_meta.py": decisions.single_file_meta,
        "meta/typescript/_meta.ts": decisions.single_file_meta,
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
