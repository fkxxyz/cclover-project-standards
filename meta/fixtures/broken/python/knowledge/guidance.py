from ._meta import Anchor, Guide, Point, Section

stale = Guide(summary="Read when the file has drifted.", title="Stale", path="docs/stale.md")
missing = Guide(summary="Read when the file was never rendered.", title="Missing", path="docs/missing.md")

long = Section(
    of=missing,
    summary="Faults in its strings",
    items=(
        "A sentence that goes on " + "and on " * 40 + "past the limit.",
        "One sentence. Then a second one.",
        "A line\nbreak.",
        Point("Cites a name that is gone.", see=lambda: gone),
    ),
)

absent = Anchor(summary="Absent", file="HAND.md")
present = Anchor(summary="Present", file="HAND.md")
