from pathlib import Path

from .._meta import ROOT, Concept, Module
from ..requirements import features
from . import decisions


class Part(Module):
    """A part of the skill, owning the tracked paths it lists."""

    paths: tuple

    def check(self):
        return [f"path does not exist: {p}" for p in self.paths if not (ROOT / p).exists()]

    def owns(self, path: str) -> int:
        return max((len(p) for p in self.paths if path == p or path.startswith(p + "/")), default=0)


one_moment_per_guide = Concept(
    summary="A guide serves one moment of a task",
    rule="A guide says which moment of a task it serves and runs in the order the task meets its steps.",
)

meta = Part(
    summary="The meta-code every project copies: the base classes, the elements, the runner, and the fixtures that define its behaviour.",
    paths=("meta",),
    because=(decisions.language_objects, decisions.one_sentence),
)

guides = Part(
    summary="The guidance for each moment of a task: guide objects, and the references they render to.",
    paths=("references", "knowledge/guides"),
    depends_on=(meta,),
    because=(decisions.files_for_readers_without_commands, one_moment_per_guide),
)

router = Part(
    summary="The skill's entry: when it loads, the agent's stance toward a project, the briefing as the first act, and the routes to the guides.",
    paths=("SKILL.md", "knowledge/skill.py"),
    depends_on=(guides,),
    because=(features.always_loaded,),
)

front_page = Part(
    summary="The public repository's front page, for a reader with no agent session, rendered from its page object.",
    paths=("README.md", "knowledge/readme.py"),
    depends_on=(guides,),
    because=(decisions.files_for_readers_without_commands,),
)

knowledge = Part(
    summary="This project's own knowledge objects, the AGENTS.md rendered from them, and the repository's ignore list.",
    paths=("knowledge", "AGENTS.md", ".gitignore"),
    depends_on=(meta,),
    because=(features.self_applied,),
)
