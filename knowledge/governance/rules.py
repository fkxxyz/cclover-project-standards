from pathlib import Path
import re

from .._meta import (
    ROOT,
    DirectoryFileLimit,
    EveryFileIsDocument,
    EveryPathHasPart,
    FileLineLimit,
    GovernanceKind,
    Guide,
    Rule,
    Situation,
    guide_name,
    many,
    objects,
    resolve,
    tests_of,
)
from .._meta.core.runtime import DESIGN_FAULT, NODE_LIMIT, runner_command
from ..architecture import decisions, strategies
from ..requirements import product
from ..requirements.features import engineering, governance


def _tree(directory: Path) -> dict:
    return {
        f.relative_to(directory).as_posix(): f.read_bytes()
        for f in directory.rglob("*.py")
    }


class CopyIsCurrent(Rule):
    """This project's copy of the meta-code is the meta-code."""

    class_kind = GovernanceKind.KNOWLEDGE

    def check(self):
        same = _tree(ROOT / "knowledge/_meta") == _tree(ROOT / "meta/python/_meta")
        return (
            []
            if same
            else ["knowledge/_meta/ differs from meta/python/_meta/: copy it"]
        )


class RoutesNameEveryGuide(Rule):
    """SKILL.md's routing table and README.md's table name every guide, and nothing else."""

    class_kind = GovernanceKind.KNOWLEDGE

    def check(self):
        expected = {f"guide {guide_name(o)}" for o in objects() if isinstance(o, Guide)}
        found = []
        for page in ("SKILL.md", "README.md"):
            rows = [
                line
                for line in (ROOT / page).read_text(encoding="utf-8").splitlines()
                if line.startswith("|")
            ]
            named = {
                n
                for line in rows
                for n in re.findall(r"`(references/[a-z-]+\.md|guide [a-z_]+)`", line)
            }
            found += [f"{page} does not route to {f}" for f in sorted(expected - named)]
            found += [
                f"{page} routes to {f}, which does not exist"
                for f in sorted(named - expected)
            ]
        return found


class OneGuidePerMoment(Rule):
    """No situation is served by two guides, which would be read together as one text no limit measures."""

    class_kind = GovernanceKind.KNOWLEDGE

    def check(self):
        guides: dict = {}
        for guide in (o for o in objects() if isinstance(o, Guide)):
            for moment in many(guide.when):
                situation = resolve(moment)
                assert isinstance(situation, Situation)
                guides.setdefault(situation.summary, []).append(guide_name(guide))
        return [
            f"guides {' and '.join(sorted(names))} serve one moment, so redesign them into one guide for that moment: {moment}"
            for moment, names in sorted(guides.items())
            if len(names) > 1
        ]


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
                            found.append(
                                f"meta/fixtures/{fixture}/{expected_dir.name}/{exp.name} has no case in cases"
                            )
        referenced = set()
        for obj in objects():
            for test in tests_of(obj):
                path, _, name = test.partition("::")
                parts = Path(path).parts
                if (
                    len(parts) == 5
                    and parts[:2] == ("meta", "fixtures")
                    and parts[3] == "expected"
                    and parts[4].endswith(".txt")
                ):
                    referenced.add((parts[2], Path(parts[4]).stem))
                elif (
                    len(parts) == 4
                    and parts[:2] == ("meta", "fixtures")
                    and parts[3] == "cases"
                    and name
                    and (parts[2], name.split()[0]) in defined
                ):
                    referenced.add((parts[2], name.split()[0]))
                else:
                    found.append(
                        f"test {test} does not point to a fixture case under meta/fixtures/"
                    )
        for fixture, case in sorted(defined - referenced):
            found.append(
                f"fixture case {fixture}/{case} is not referenced by any verifiable claim object"
            )
        return found


class EntryFitsANode(Rule):
    """SKILL.md, which every session loads whole, is one node."""

    class_kind = GovernanceKind.KNOWLEDGE

    def check(self):
        size = len((ROOT / "SKILL.md").read_text(encoding="utf-8"))
        return (
            []
            if size <= NODE_LIMIT
            else [
                f"SKILL.md has {size} characters, over {NODE_LIMIT}. {DESIGN_FAULT} Run `{runner_command()} guide over_limit`"
            ]
        )


entry_fits_a_node = EntryFitsANode(
    summary="SKILL.md stays within the node limit.",
    because=(product.briefing_read_whole,),
    why="Every session loads it whole, so what only some moments need costs all of them and buries what every one needs.",
)
copy_is_current = CopyIsCurrent(
    summary="knowledge/_meta/ is a byte-for-byte copy of meta/python/_meta/.",
    because=(decisions.plain_overwrite,),
    why="The project runs the meta-code's checks against its own objects, so a copy that differs hides which behaviour it has.",
)
every_path_has_part = EveryPathHasPart(
    summary="Every tracked top-level path belongs to a declared module.",
)
routes_name_every_guide = RoutesNameEveryGuide(
    summary="The routing tables in SKILL.md and README.md name every guide, and nothing else.",
    because=(strategies.routed_guidance, governance.front_page),
    why="The routing table is the one place a fresh session is sent to a guide, and the README is where a person reads what each guide covers.",
)
one_guide_per_moment = OneGuidePerMoment(
    summary="No two guides serve one moment of a task.",
    because=(strategies.routed_guidance,),
    why="Two guides read at one moment are one text that the node limit measures as two.",
)
every_test_is_referenced = EveryFixtureCaseIsReferenced(
    summary="Every fixture case under meta/fixtures/ is referenced by a verifiable claim object, every `tests` entry points to one, and no expected file is orphaned.",
    because=(engineering.admitted, decisions.fixtures_define),
    why="A fixture case that no criterion names is a test with no claim behind it, so it leaves as the suite is tidied.",
)
file_lines = FileLineLimit(
    summary="Hand-maintained Python and TypeScript files and meta scripts outside fixtures stay within 500 lines warned and 800 lines maximum unless a `Decision` says the size is right.",
    globs=("**/*.py", "**/*.ts", "meta/test", "meta/update"),
    exclude=("knowledge/_meta/**", "meta/fixtures/**"),
)
directory_entries = DirectoryFileLimit(
    summary="Tracked directories outside fixtures stay within 12 direct entries warned and 20 maximum unless a `Decision` says the count is right.",
    exclude=("meta/fixtures/**",),
)
every_doc = EveryFileIsDocument(
    summary="Every tracked or unignored Markdown file outside `Generated` is covered by a `Decision`-backed `Document` or whitelist entry.",
    whitelist={"meta/fixtures/**": decisions.fixtures_define},
)
