from .._meta import Goal, Quality

maintainable = Goal(
    summary="Keep any software project an agent works in under control across sessions, in its code and in its knowledge.",
    text=(
        "Each task designs before it codes, verifies minimally, updates the knowledge its change affects, and reports the debt and knowledge problems it introduced or found.",
        "Judgment is the agent's and trade-offs are the user's, so the skill makes costs visible rather than deciding them.",
    ),
)

briefing_read_whole = Quality(
    summary="A session reads a project's briefing in full before acting.",
    target="The first layer stays within the project's budget, measured on every run.",
)
