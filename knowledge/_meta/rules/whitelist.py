"""What excuses a rule's finding: whitelist validation and the soft limit warnings."""

from ..core.files import glob_match
from ..core.runtime import DESIGN_FAULT, runner_command
from ..core.model import resolve
from ..schema.architecture import Decision


def whitelist_hit(path: str, target: str) -> bool:
    if any(c in target for c in "*?["):
        return glob_match(path, target)
    return path == target


def validate_whitelist(active: set[str], whitelist: dict) -> tuple[list[str], set[str]]:
    """A whitelisted target passes only under a `Decision` that the thing is right as it is, and fails when stale."""
    found = []
    valid_exempt: set[str] = set()
    for target, reason in sorted(whitelist.items()):
        if not isinstance(resolve(reason), Decision):
            found.append(f"whitelist for {target} must reference a Decision")
            continue
        matched = {p for p in active if whitelist_hit(p, target)}
        if not matched:
            found.append(f"whitelist for {target} is stale")
        else:
            valid_exempt |= matched
    return found, valid_exempt


def check_limit(
    hits: list[tuple[str, int]],
    warn_limit: int,
    max_limit: "int | None",
    whitelist: dict,
    over_msg,
) -> list[str]:
    long = {
        target
        for target, n in hits
        if n > warn_limit or (max_limit is not None and n > max_limit)
    }
    found, valid_exempt = validate_whitelist(long, whitelist)
    if max_limit is not None:
        for target, count in sorted(hits, key=lambda item: (-item[1], item[0])):
            if count > max_limit and target not in valid_exempt:
                found.append(over_msg(target, count, max_limit))
    return found


def warn_over_limit(
    hits: list[tuple[str, int]],
    warn_limit: int,
    max_limit: "int | None",
    whitelist: dict,
    singular: str,
    plural: str,
    unit: str,
) -> list[str]:
    """The soft limit only: what passes the maximum unnoticed, and what passes the soft one under no Decision."""
    soft = []
    for target, count in sorted(hits, key=lambda item: (-item[1], item[0])):
        if count <= warn_limit:
            continue
        if target in whitelist and isinstance(resolve(whitelist[target]), Decision):
            continue
        if max_limit is not None and count > max_limit:
            continue
        soft.append((target, count))
    if not soft:
        return []
    noun = singular if len(soft) == 1 else plural
    worst = ", ".join(f"{t} ({n})" for t, n in soft[:3])
    return [
        f"{len(soft)} {noun} over {warn_limit} {unit}, worst: {worst}. {DESIGN_FAULT} "
        f"Run `{runner_command()} guide over_limit`"
    ]
