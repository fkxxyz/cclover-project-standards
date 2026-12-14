import re
import subprocess

from .._meta import ROOT, Generated, Rule, objects
from . import modules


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


class RoutesNameEveryReference(Rule):
    """SKILL.md's routing table and README.md's reference table name exactly the files in references/."""

    def check(self):
        files = {p.relative_to(ROOT).as_posix() for p in (ROOT / "references").glob("*.md")}
        found = []
        for page in ("SKILL.md", "README.md"):
            named = set(re.findall(r"^\|.*?`(references/[a-z-]+\.md)`", (ROOT / page).read_text(encoding="utf-8"), re.M))
            found += [f"{page} does not route to {f}" for f in sorted(files - named)]
            found += [f"{page} routes to {f}, which does not exist" for f in sorted(named - files)]
        return found


copy_is_current = CopyIsCurrent(summary="knowledge/_meta.py is a byte-for-byte copy of meta/python/_meta.py.")
every_path_has_part = EveryPathHasPart(summary="Every tracked top-level path belongs to exactly one part.")
routes_name_every_reference = RoutesNameEveryReference(summary="The routing tables in SKILL.md and README.md name every reference and nothing else.")
