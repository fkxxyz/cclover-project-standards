from .. import project
from .._meta import BRIEFING_RULE, Generated
from ..requirements import users


class AgentsMd(Generated):
    def render(self):
        return (
            f"# {project.name}\n\n"
            "Before any other action, run `python -m knowledge` and read all of it: this project's goal, parts, "
            "standards and the health of its knowledge.\n\n"
            f"{BRIEFING_RULE}\n"
        )


agents_md = AgentsMd(
    summary="AGENTS.md, which every agent framework loads, names the briefing and nothing else.",
    path="AGENTS.md",
    when=users.session_start,
)
