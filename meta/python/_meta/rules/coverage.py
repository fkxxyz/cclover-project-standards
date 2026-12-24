"""Coverage: every document, test and top-level path is named by the knowledge."""

import dataclasses
from pathlib import Path, PurePosixPath

from ..core.files import glob_match, project_files
from ..core.model import RESTS_ON, many, resolve, tests_of
from ..core.runtime import ROOT, current_graph, objects
from ..schema.architecture import Debt
from ..schema.governance import GovernanceKind, Rule
from .whitelist import validate_whitelist, whitelist_hit

DOCUMENT_GLOB = (
    "**/*.md"  # what must be registered even when no rule of the project asks for more
)


def unregistered(globs: tuple) -> list[str]:
    """The project files matching a glob that no object accounts for."""
    covered = [c for o in objects() for c in o.covered_paths()]
    exact = {c for c in covered if not c.endswith("/")}
    prefixes = tuple(c for c in covered if c.endswith("/"))
    return [
        p
        for p in project_files()
        if any(glob_match(p, g) for g in globs)
        and p not in exact
        and not p.startswith(prefixes)
    ]


def unguarded_documents() -> list[str]:
    """The unregistered Markdown files that no `EveryFileIsDocument` of the project looks at."""
    rules = [o for o in objects() if isinstance(o, EveryFileIsDocument)]
    return [
        p
        for p in unregistered((DOCUMENT_GLOB,))
        if not any(glob_match(p, g) for r in rules for g in many(r.glob))
    ]


def unowned(exclude: tuple = ()) -> list[str]:
    """The top-level paths holding a project file that no module owns."""
    graph = current_graph()
    return sorted(
        {
            PurePosixPath(p).parts[0]
            for p in project_files()
            if not any(glob_match(p, pat) for pat in exclude) and graph.owner(p) is None
        }
    )


def unguarded_paths() -> list[str]:
    """The unowned paths of a project that declares no `EveryPathHasPart`, which is checked without one."""
    if any(isinstance(o, EveryPathHasPart) for o in objects()):
        return []
    return unowned()


def unused_code() -> list[str]:
    """The code files no entry reaches and no `EveryFileIsUsed` of the project excuses."""
    unused = current_graph().unused()
    excused: set = set()
    for rule in objects():
        if isinstance(rule, EveryFileIsUsed):
            excused |= validate_whitelist(set(unused), rule.whitelist)[1]
    return [p for p in unused if p not in excused]


class EveryFileIsUsed(Rule):
    """The exceptions to every code file being reached from an entry, which is checked without this rule: a project
    declares it to whitelist a file with a `Decision` or `Debt`."""

    carried_reason = "Code nothing reaches is still read, searched and maintained."
    class_kind = GovernanceKind.WORKFLOW
    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    whitelist: dict = dataclasses.field(default_factory=dict)

    def check(self):
        return validate_whitelist(set(current_graph().unused()), self.whitelist)[0]

    def warn(self):
        debt_items = [
            p
            for p in current_graph().unused()
            if any(
                whitelist_hit(p, target) and isinstance(resolve(reason), Debt)
                for target, reason in self.whitelist.items()
            )
        ]
        if not debt_items:
            return []
        noun = "file" if len(debt_items) == 1 else "files"
        return [
            f"{len(debt_items)} Debt-whitelisted unused {noun}, first: {', '.join(debt_items[:3])}"
        ]


class EveryFileIsDocument(Rule):
    """Every tracked or unignored file matching `glob` is a `Generated` or `Document` object unless whitelisted
    with a `Decision` or `Debt`."""

    carried_reason = "A document the knowledge does not name goes stale unnoticed and is still believed."
    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    glob: "str | tuple[str, ...]" = DOCUMENT_GLOB
    whitelist: dict = dataclasses.field(default_factory=dict)

    def _candidates(self) -> list[str]:
        return unregistered(many(self.glob))

    def check(self):
        candidates = self._candidates()
        found, exempt = validate_whitelist(set(candidates), self.whitelist)
        loose = [p for p in candidates if p not in exempt]
        if loose:
            label = ", ".join(many(self.glob))
            noun = "file matches" if len(loose) == 1 else "files match"
            found.append(
                f"{len(loose)} {noun} {label} and no Document or Generated names them, first: {', '.join(loose[:3])}"
            )
        return found

    def warn(self):
        debt_items = [
            p
            for p in self._candidates()
            if any(
                whitelist_hit(p, target) and isinstance(resolve(reason), Debt)
                for target, reason in self.whitelist.items()
            )
        ]
        if not debt_items:
            return []
        noun = "document" if len(debt_items) == 1 else "documents"
        return [
            f"{len(debt_items)} Debt-whitelisted {noun}, first: {', '.join(debt_items[:3])}"
        ]


class EveryTestIsReferenced(Rule):
    """Every test file matching `glob` (relative to the root, outside `unmigrated` prefixes) is named in `tests` on a
    verifiable claim object, and every `tests` path matches a declared test rule's `glob`.
    """

    carried_reason = "A test no claim names proves nothing anyone can retire it by, so the suite only grows."
    class_kind = GovernanceKind.WORKFLOW
    glob: str
    unmigrated: (
        tuple
    ) = ()  # directory or path prefixes whose unreferenced test files are warned until migrated

    def _matches(self) -> set[str]:
        return {p for p in project_files() if glob_match(p, self.glob)}

    def entry_files(self):
        return "the test glob of", sorted(
            self._matches() | set(super().entry_files()[1])
        )

    def _named(self) -> set[str]:
        return {
            Path(t.partition("::")[0]).as_posix()
            for o in objects()
            for t in tests_of(o)
        }

    def _under_unmigrated(self, path: str) -> bool:
        return any(
            path == p or path.startswith(p.rstrip("/") + "/") for p in self.unmigrated
        )

    def check(self):
        named = self._named()
        loose = sorted(
            p
            for p in self._matches()
            if p not in named and not self._under_unmigrated(p)
        )
        found = (
            [
                f"{len(loose)} test files match {self.glob} and no claim names them, first: {', '.join(loose[:3])}"
            ]
            if loose
            else []
        )
        rules = [o for o in objects() if isinstance(o, EveryTestIsReferenced)]
        if rules and rules[0] is self:
            allowed = set().union(*(r._matches() for r in rules))
            for o in objects():
                for t in tests_of(o):
                    path = Path(t.partition("::")[0]).as_posix()
                    if (ROOT / path).is_file() and path not in allowed:
                        found.append(
                            f"test {t} does not match any EveryTestIsReferenced glob"
                        )
        return found

    def warn(self):
        if not self.unmigrated:
            return []
        named = self._named()
        legacy = [
            p for p in self._matches() if p not in named and self._under_unmigrated(p)
        ]
        if not legacy:
            return []
        n = len(legacy)
        return [
            f"{n} test file{'s' * (n != 1)} under unmigrated still {'lack' if n != 1 else 'lacks'} a claim"
        ]


class EveryPathHasPart(Rule):
    """The exceptions to every top-level path belonging to a module, which is checked without this rule: a project
    declares it to exclude paths or to whitelist one with a `Decision` or `Debt`."""

    carried_reason = (
        "A path no module owns is found by no one who asks what binds a change there."
    )
    class_kind = GovernanceKind.LAYOUT
    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    exclude: tuple = ()
    whitelist: dict = dataclasses.field(default_factory=dict)

    def check(self):
        candidates = unowned(self.exclude)
        found, exempt = validate_whitelist(set(candidates), self.whitelist)
        for top in candidates:
            if top not in exempt:
                found.append(f"no module owns {top}")
        return found

    def warn(self):
        debt_items = [
            top
            for top in unowned(self.exclude)
            if any(
                whitelist_hit(top, target) and isinstance(resolve(reason), Debt)
                for target, reason in self.whitelist.items()
            )
        ]
        if not debt_items:
            return []
        noun = "path" if len(debt_items) == 1 else "paths"
        return [
            f"{len(debt_items)} Debt-whitelisted unowned {noun}, first: {', '.join(debt_items[:3])}"
        ]
