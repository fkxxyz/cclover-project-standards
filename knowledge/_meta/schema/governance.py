"""Repository governance: rules, standards and placements."""

from pathlib import PurePosixPath
from typing import ClassVar

from ..core.model import RESTS_ON, CodeObject, Kind, KnowledgeObject
from ..core.runtime import ROOT


class GovernanceKind(Kind):
    LAYOUT = "layout"
    WORKFLOW = "workflow"
    KNOWLEDGE = "knowledge"


class Rule(CodeObject):
    question = "Which property of the whole project holds, and how is it checked?"
    reasoned = "because"
    anywhere = True
    class_kind: ClassVar["GovernanceKind | None"] = None
    relations = {"because": RESTS_ON}
    kind: "GovernanceKind | None" = None
    because: tuple = ()  # empty when the class gives the reason
    tests: tuple = ()

    def tag(self) -> str:
        k = self.governance_kind()
        return k.name if k else ""

    def governance_kind(self):
        return self.kind or type(self).class_kind

    def binding(self):
        return [f"Why: {self.class_reason}"] if self.class_reason else []


class Standard(KnowledgeObject):
    question = "What must every session know or do, whatever its task?"
    full = True
    reasoned = "because"
    anywhere = True
    relations = {"because": RESTS_ON}
    rule: str
    because: tuple
    kind: "GovernanceKind | None" = None

    def governance_kind(self):
        return self.kind

    def tag(self) -> str:
        return self.kind.name if self.kind else ""

    def prose(self):
        return [self.rule] + super().prose()


class Placement(CodeObject):
    question = (
        "Where does a kind of file or artifact belong in this repository, and why?"
    )
    reasoned = "because"
    anywhere = True
    relations = {"because": RESTS_ON}
    path: str
    because: tuple
    rule: str = ""
    optional: bool = False

    def governance_kind(self):
        return GovernanceKind.LAYOUT

    def tag(self) -> str:
        return self.path

    def prose(self):
        return ([self.rule] if self.rule else []) + super().prose()

    def check(self):
        p = self.path.strip()
        if not p or p.startswith("/") or ".." in PurePosixPath(p).parts:
            return [f"invalid placement path: {self.path}"]
        if self.optional:
            return []
        base_parts = []
        for part in PurePosixPath(p).parts:
            if any(c in part for c in "*?["):
                break
            base_parts.append(part)
        base = "/".join(base_parts)
        if base and not (ROOT / base).exists():
            return [f"path does not exist: {self.path}"]
        return []
