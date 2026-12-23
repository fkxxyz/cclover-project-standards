"""Coverage: every document, test and top-level path is named by the knowledge."""

import dataclasses
from pathlib import Path, PurePosixPath

from ..core.files import glob_match, project_files
from ..core.model import RESTS_ON, many, resolve
from ..core.runtime import ROOT, objects
from ..schema.architecture import Concept, Constraint, Debt, Decision, Module, Scenario
from ..schema.documents import unregistered
from ..schema.governance import GovernanceKind, Rule
from ..schema.requirements import Criterion, Quality
from .whitelist import validate_whitelist, whitelist_hit


class EveryFileIsDocument(Rule):
    """Every tracked or unignored file matching `glob` is a `Generated` or `Document` object unless whitelisted
    with a `Decision` or `Debt`."""

    class_reason = "A Markdown file no object names is prose nothing checks, so it drifts from the code while later sessions trust it."

    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    glob: "str | tuple[str, ...]" = "**/*.md"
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


TESTED = (Criterion, Quality, Constraint, Scenario, Concept, Decision, Rule)


class EveryTestIsReferenced(Rule):
    """Every test file matching `glob` (relative to the root, outside `unmigrated` prefixes) is named in `tests` on a
    verifiable claim object, and every `tests` path matches a declared test rule's `glob`.
    """

    class_reason = "A test that proves no stated claim cannot leave with a claim, so tests only accumulate and nothing says what each one guards."
    class_kind = GovernanceKind.WORKFLOW
    glob: str
    unmigrated: (
        tuple
    ) = ()  # directory or path prefixes whose unreferenced test files are warned until migrated

    def _matches(self) -> set[str]:
        return {
            p.relative_to(ROOT).as_posix() for p in ROOT.glob(self.glob) if p.is_file()
        }

    def _under_unmigrated(self, path: str) -> bool:
        return any(
            path == p or path.startswith(p.rstrip("/") + "/") for p in self.unmigrated
        )

    def check(self):
        named = {
            Path(t.partition("::")[0]).as_posix()
            for o in objects()
            if isinstance(o, TESTED)
            for t in getattr(o, "tests", ())
        }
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
                if isinstance(o, TESTED):
                    for t in getattr(o, "tests", ()):
                        path = Path(t.partition("::")[0]).as_posix()
                        if (ROOT / path).is_file() and path not in allowed:
                            found.append(
                                f"test {t} does not match any EveryTestIsReferenced glob"
                            )
        return found

    def warn(self):
        if not self.unmigrated:
            return []
        named = {
            Path(t.partition("::")[0]).as_posix()
            for o in objects()
            if isinstance(o, TESTED)
            for t in getattr(o, "tests", ())
        }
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
    """Every tracked top-level path belongs to a declared module unless excluded or whitelisted with a `Decision` or `Debt`."""

    class_reason = "Every tracked top-level path belongs to a declared module or whitelisted exception so files cannot drift outside the map."
    class_kind = GovernanceKind.LAYOUT
    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    exclude: tuple = ()
    whitelist: dict = dataclasses.field(default_factory=dict)

    def _unowned(self) -> list[str]:
        modules = [o for o in objects() if isinstance(o, Module)]
        loose = set()
        for path in project_files():
            if any(glob_match(path, pat) for pat in self.exclude):
                continue
            if not any(m.owns(path) > 0 for m in modules):
                loose.add(PurePosixPath(path).parts[0])
        return sorted(loose)

    def check(self):
        candidates = self._unowned()
        found, exempt = validate_whitelist(set(candidates), self.whitelist)
        for top in candidates:
            if top not in exempt:
                found.append(f"no module owns {top}")
        return found

    def warn(self):
        debt_items = [
            top
            for top in self._unowned()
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
