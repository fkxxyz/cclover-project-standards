"""Coverage: every document, test and top-level path is named by the knowledge."""

import dataclasses
from pathlib import Path, PurePosixPath

from ..core.files import glob_match, project_files
from ..core.model import RESTS_ON, many, tests_of
from ..core.runtime import ROOT, current_graph, objects, scanned
from ..schema import control
from ..schema.architecture import above
from ..schema.documents import Generated, sections_of
from ..schema.governance import GovernanceKind, Rule
from .whitelist import validate_whitelist

DOCUMENT_GLOB = (
    "**/*.md"  # what must be registered even when no rule of the project asks for more
)
DEFAULT_GUIDE_FILES = (
    20  # recursive non-generated files above which a module needs guide sections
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
    declares it to whitelist a file with a `Decision`."""

    own_need = control.nothing_unused
    class_kind = GovernanceKind.WORKFLOW
    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    whitelist: dict = dataclasses.field(default_factory=dict)

    def check(self):
        return validate_whitelist(set(current_graph().unused()), self.whitelist)[0]


class EveryFileIsDocument(Rule):
    """Every tracked or unignored file matching `glob` is a `Generated` or `Document` object unless whitelisted
    with a `Decision`."""

    own_need = control.knowledge_true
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


class EveryTestIsReferenced(Rule):
    """Every test file matching `glob` is named in `tests` on a verifiable claim object, and every `tests` path matches a
    declared test rule's `glob`.
    """

    own_need = control.proofs_anchored
    class_kind = GovernanceKind.WORKFLOW
    glob: str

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

    def check(self):
        named = self._named()
        loose = sorted(p for p in self._matches() if p not in named)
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


def recursive_file_counts(exclude: tuple = ()) -> dict:
    """Count of files the project maintains, neither generated nor the copied meta-code, per module and its ancestors."""

    def count():
        graph = current_graph()
        generated = {
            Path(o.path).as_posix() for o in objects() if isinstance(o, Generated)
        }
        totals: dict = {}
        for path in project_files():
            if (
                path in generated
                or path.startswith("knowledge/_meta/")
                or any(glob_match(path, pat) for pat in exclude)
            ):
                continue
            owner = graph.owner(path)
            if owner is None:
                continue
            totals[owner] = totals.get(owner, 0) + 1
            for whole in above(owner):
                totals[whole] = totals.get(whole, 0) + 1
        return totals

    return scanned(("module_files", exclude), count)


def unguarded_large_modules() -> list[tuple[str, str]]:
    """Large modules without guide sections in a project that declares no `EveryLargeModuleHasGuide`."""
    if any(isinstance(o, EveryLargeModuleHasGuide) for o in objects()):
        return []
    graph = current_graph()
    counts = recursive_file_counts()
    return [
        (
            graph.name_of[m],
            f"has {counts[m]} files, over {DEFAULT_GUIDE_FILES}, and no guide sections: add Section(of=...) citing code with Source, or whitelist it in EveryLargeModuleHasGuide with a Decision",
        )
        for m in graph.modules
        if counts.get(m, 0) > DEFAULT_GUIDE_FILES and not sections_of(m)
    ]


class EveryLargeModuleHasGuide(Rule):
    """Every module with more than `max_files` recursive non-generated files carries guide sections citing its code
    unless whitelisted with a `Decision`."""

    own_need = control.found_directly
    class_kind = GovernanceKind.KNOWLEDGE
    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    max_files: int = DEFAULT_GUIDE_FILES
    exclude: tuple = ()
    whitelist: dict = dataclasses.field(default_factory=dict)

    def check(self):
        graph = current_graph()
        counts = recursive_file_counts(self.exclude)
        active = {
            graph.name_of[m]: counts[m]
            for m in graph.modules
            if counts.get(m, 0) > self.max_files and not sections_of(m)
        }
        found, exempt = validate_whitelist(set(active), self.whitelist)
        for name in sorted(active):
            if name not in exempt:
                found.append(
                    f"{name} has {active[name]} files, over {self.max_files}, and no guide sections: add Section(of=...) citing code with Source, or whitelist it with a Decision"
                )
        return found


class EveryPathHasPart(Rule):
    """The exceptions to every top-level path belonging to a module, which is checked without this rule: a project
    declares it to exclude paths or to whitelist one with a `Decision`."""

    own_need = control.found_directly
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
