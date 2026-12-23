"""What excuses a rule's finding: whitelist validation, the size ratchet and limit warnings."""

import dataclasses
from typing import ClassVar

from ..core.element import Element, show_item
from ..core.files import glob_match
from ..core.model import RESTS_ON, resolve
from ..schema.architecture import Debt, Decision


@dataclasses.dataclass(frozen=True)
class Oversize(Element):
    """A file's size debt: the Debt that carries it, and the exact line count carried."""

    relations: ClassVar[dict] = {"debt": RESTS_ON}
    debt: object
    lines: int

    def shown(self, names):
        return f"{self.lines} lines, {show_item(names, self.debt)}"


def whitelist_hit(path: str, target: str) -> bool:
    if any(c in target for c in "*?["):
        return glob_match(path, target)
    return path == target


def validate_whitelist(active: set[str], whitelist: dict) -> tuple[list[str], set[str]]:
    found = []
    valid_exempt: set[str] = set()
    for target, reason in sorted(whitelist.items()):
        resolved = resolve(reason)
        if not isinstance(resolved, (Decision, Debt)):
            found.append(f"whitelist for {target} must reference a Decision or Debt")
            continue
        matched = {p for p in active if whitelist_hit(p, target)}
        if not matched:
            found.append(f"whitelist for {target} is stale")
        else:
            valid_exempt |= matched
    return found, valid_exempt


def check_limit(
    hits: list[tuple[str, int]], max_limit: "int | None", whitelist: dict, over_msg
) -> list[str]:
    found, valid_exempt = validate_whitelist({target for target, _ in hits}, whitelist)
    if max_limit is not None:
        over = sorted(
            (
                (target, n)
                for target, n in hits
                if n > max_limit and target not in valid_exempt
            ),
            key=lambda item: (-item[1], item[0]),
        )
        for target, count in over:
            found.append(over_msg(target, count, max_limit))
    return found


def check_ratchet(
    counts: dict[str, int], warn_lines: int, max_lines: "int | None", whitelist: dict
) -> list[str]:
    """A Decision excuses a file as it stands, while a Debt holds its file at exactly the count it records."""
    carried = {
        t: e
        for t, e in whitelist.items()
        if isinstance(e, Oversize) or isinstance(resolve(e), Debt)
    }
    long = {
        p
        for p, n in counts.items()
        if n > warn_lines or (max_lines is not None and n > max_lines)
    }
    found, excused = validate_whitelist(
        long, {t: e for t, e in whitelist.items() if t not in carried}
    )
    for target, entry in sorted(carried.items()):
        n = counts.get(target)
        if isinstance(entry, Oversize) and not isinstance(resolve(entry.debt), Debt):
            found.append(
                f"whitelist for {target} puts no Debt in Oversize: a Decision excuses a file bare"
            )
        elif n is None:
            if any(c in target for c in "*?"):
                found.append(
                    f"whitelist for {target} is a glob: a Debt entry carries one file"
                )
            else:
                found.append(f"whitelist for {target} is stale")
        elif max_lines is None or n <= max_lines:
            found.append(
                f"{target} has {n} lines, within the maximum: remove its whitelist entry"
            )
        elif not isinstance(entry, Oversize) or type(entry.lines) is not int:
            found.append(
                f"whitelist for {target} must record the lines its Debt carries: Oversize(debt, {n})"
            )
        else:
            excused.add(target)
            if n > entry.lines:
                found.append(
                    f"{target} has {n} lines, over the {entry.lines} its Debt carries: split it by responsibility, do not raise the number"
                )
            elif n < entry.lines:
                found.append(
                    f"{target} has {n} lines, under the {entry.lines} its Debt carries: record {n} so it cannot grow back"
                )
    if max_lines is not None:
        for target, n in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
            if n > max_lines and target not in excused:
                found.append(
                    f"{target} has {n} lines, over {max_lines}: split it, or whitelist it with a Decision that the size is right or as Oversize(debt, {n})"
                )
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
    soft = []
    debt_items = []
    for target, count in sorted(hits, key=lambda item: (-item[1], item[0])):
        if count <= warn_limit:
            continue
        if target in whitelist:
            resolved = resolve(whitelist[target])
            if isinstance(resolved, Decision):
                continue
            if isinstance(resolved, Debt):
                debt_items.append((target, count))
                continue
        if max_limit is not None and count > max_limit:
            continue
        soft.append((target, count))
    out = []
    if soft:
        noun = singular if len(soft) == 1 else plural
        worst = ", ".join(f"{t} ({n})" for t, n in soft[:3])
        out.append(f"{len(soft)} {noun} over {warn_limit} {unit}, worst: {worst}")
    if debt_items:
        noun = singular if len(debt_items) == 1 else plural
        worst = ", ".join(f"{t} ({n})" for t, n in debt_items[:3])
        out.append(
            f"{len(debt_items)} Debt-whitelisted {noun} over {warn_limit} {unit}, worst: {worst}"
        )
    return out
