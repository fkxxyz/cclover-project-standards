import re
import subprocess

from .._meta import ROOT, Guide, Rule, _short, objects
from ..requirements import features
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
        loose = sorted({t.split("/")[0] for t in tracked if not any(p.owns(t) for p in parts)})
        return [f"no part owns {p}" for p in loose]


class RoutesNameEveryGuide(Rule):
    """SKILL.md's routing table and README.md's table name every guide and every file in references/, and nothing else."""

    def check(self):
        files = {p.relative_to(ROOT).as_posix() for p in (ROOT / "references").glob("*.md")}
        files |= {f"guide {_short(o)}" for o in objects() if isinstance(o, Guide)}
        found = []
        for page in ("SKILL.md", "README.md"):
            rows = [line for line in (ROOT / page).read_text(encoding="utf-8").splitlines() if line.startswith("|")]
            named = {n for line in rows for n in re.findall(r"`(references/[a-z-]+\.md|guide [a-z_]+)`", line)}
            found += [f"{page} does not route to {f}" for f in sorted(files - named)]
            found += [f"{page} routes to {f}, which does not exist" for f in sorted(named - files)]
        return found


copy_is_current = CopyIsCurrent(
    summary="knowledge/_meta.py is a byte-for-byte copy of meta/python/_meta.py.", because=(decisions.plain_overwrite,)
)
every_path_has_part = EveryPathHasPart(
    summary="Every tracked top-level path belongs to exactly one part.", because=(features.one_command,)
)
routes_name_every_guide = RoutesNameEveryGuide(
    summary="The routing tables in SKILL.md and README.md name every guide and every reference file, and nothing else.",
    because=(strategies.routed_guidance, features.public),
)
