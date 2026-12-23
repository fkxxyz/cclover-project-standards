from ._meta import Anchor, Document, Guide, Page, Point, Section, Situation, Step, Unknown

drifting = Situation(summary="A rendered file may have drifted from its objects.")
stale = Page(summary="Read when the file has drifted.", title="Stale", path="docs/stale.md", when=drifting)
missing = Page(summary="Read when the file was never rendered.", title="Missing", path="docs/missing.md", when=drifting)
entry = Page(summary="Before any other action, run `python -m knowledge`.", title="Broken", path="AGENTS.md", when=drifting)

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

bare_doc = Document(summary="Unjustified prose", path="docs/stale.md", when=drifting)
unplaced = Guide(summary="Guidance no situation asks for", title="Unplaced", when="Whenever it seems useful.")

absent = Anchor(summary="Absent", file="HAND.md")
present = Anchor(summary="Present", file="HAND.md")

unprintable = Guide(summary="Holds what cannot be printed", title="Unprintable", when=drifting)
broken_items = Section(
    of=unprintable,
    summary="Broken items",
    items=(
        drifting,
        Unknown(),
        Point("Cites a sentence.", see="the other guide"),
        Step("Explain it.", how=Unknown()),
    ),
)
