from .._meta import Constraint

installed_by_name = Constraint(
    summary="The directory's name and path are used outside it; renaming or moving it means changing every user.",
    text=(
        "The skill is installed as the symlink `~/.agents/skills/cclover-project-standards`.",
        "Pi's methodology extension `~/pi/extensions/code/methodology/project-standards.ts` names it, tested by `~/pi/tests/thinking-methodology.test.ts`.",
    ),
)

standard_library_only = Constraint(
    summary="The meta-code uses the standard library only and runs with no build step, because every project copies it.",
    text=("A TypeScript project must not need Python, so each language gets its own copy.",),
)

hand_written_skill = Constraint(
    summary="SKILL.md is written by hand, by the user's decision, though the agent framework loads it by its path.",
)
