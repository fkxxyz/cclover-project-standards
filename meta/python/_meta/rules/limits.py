"""Size limits on files and directories."""

import dataclasses
from pathlib import Path, PurePosixPath

from ..core.elements import Oversize
from ..core.files import glob_match, project_files
from ..core.model import RESTS_ON
from ..core.runtime import ROOT, objects, scanned
from ..schema.documents import Generated
from ..schema.governance import GovernanceKind, Rule
from .whitelist import check_limit, check_ratchet, warn_over_limit


class FileLineLimit(Rule):
    """Source files matching `globs` stay within `warn_lines` warned and `max_lines` maximum unless whitelisted: a
    `Decision` says the size is right, and `Oversize(debt, lines)` carries a wrong size that may only shrink.
    """

    class_reason = "A long file loads unrelated code into every change that touches it, so its size is capped and an exception names its own reason, and a size carried as debt never grows."
    class_kind = GovernanceKind.WORKFLOW
    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    globs: tuple
    warn_lines: int = 500
    max_lines: "int | None" = 800
    exclude: tuple = ()
    whitelist: dict = dataclasses.field(default_factory=dict)

    def _scan(self) -> list[tuple[str, int]]:
        return scanned(self, self._count)

    def _count(self) -> list[tuple[str, int]]:
        generated = {
            Path(o.path).as_posix() for o in objects() if isinstance(o, Generated)
        }
        hits = []
        for path in project_files():
            if path in generated or any(glob_match(path, pat) for pat in self.exclude):
                continue
            if not any(glob_match(path, pat) for pat in self.globs):
                continue
            lines = len(
                (ROOT / path).read_text(encoding="utf-8", errors="replace").splitlines()
            )
            hits.append((path, lines))
        return hits

    def check(self):
        return check_ratchet(
            dict(self._scan()), self.warn_lines, self.max_lines, self.whitelist
        )

    def warn(self):
        return warn_over_limit(
            self._scan(),
            self.warn_lines,
            self.max_lines,
            {
                t: e.debt if isinstance(e, Oversize) else e
                for t, e in self.whitelist.items()
            },
            "file",
            "files",
            "lines",
        )


class DirectoryFileLimit(Rule):
    """Tracked directories stay within `warn_files` direct entries warned and `max_files` maximum unless whitelisted
    with a `Decision` or `Debt`."""

    class_reason = "A flat directory hides module boundaries and forces broad scans, so its entries are capped and an exception names its own reason."
    class_kind = GovernanceKind.LAYOUT
    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    warn_files: int = 12
    max_files: "int | None" = 20
    exclude: tuple = ()
    whitelist: dict = dataclasses.field(default_factory=dict)

    def _scan(self) -> list[tuple[str, int]]:
        return scanned(self, self._count)

    def _count(self) -> list[tuple[str, int]]:
        generated = {
            Path(o.path).as_posix() for o in objects() if isinstance(o, Generated)
        }
        entries: dict[str, set[str]] = {}
        for path in project_files():
            if path in generated or any(glob_match(path, pat) for pat in self.exclude):
                continue
            parts = PurePosixPath(path).parts
            for i in range(len(parts)):
                parent = "." if i == 0 else "/".join(parts[:i])
                if parent != "." and any(
                    glob_match(parent, pat) for pat in self.exclude
                ):
                    break
                entries.setdefault(parent, set()).add(parts[i])
        hits = [
            (d, len(children))
            for d, children in entries.items()
            if len(children) > self.warn_files
            or (self.max_files is not None and len(children) > self.max_files)
        ]
        return hits

    def check(self):
        return check_limit(
            self._scan(),
            self.max_files,
            self.whitelist,
            lambda d, n, m: (
                f"{d} has {n} entries, over {m}: split into subdirectories or whitelist with a Decision or Debt"
            ),
        )

    def warn(self):
        return warn_over_limit(
            self._scan(),
            self.warn_files,
            self.max_files,
            self.whitelist,
            "directory",
            "directories",
            "entries",
        )
