import { Anchor, Document, Guide, KnowledgeObject, Page, Point, Section, Situation, Step, Unknown } from "./_meta/index.ts";

class NameError extends Error {}
const gone = (): KnowledgeObject => {
  throw new NameError("name 'gone' is not defined");
};

export const drifting = new Situation({ summary: "A rendered file may have drifted from its objects." });
export const stale = new Page({
  summary: "Read when the file has drifted.",
  title: "Stale",
  path: "docs/stale.md",
  when: drifting,
});
export const missing = new Page({
  summary: "Read when the file was never rendered.",
  title: "Missing",
  path: "docs/missing.md",
  when: drifting,
});
export const entry = new Page({
  summary: "Before any other action, run `python -m knowledge`.",
  title: "Broken",
  path: "AGENTS.md",
  when: drifting,
});

export const long = new Section({
  of: missing,
  summary: "Faults in its strings",
  items: [
    "A sentence that goes on " + "and on ".repeat(40) + "past the limit.",
    "One sentence. Then a second one.",
    "A line\nbreak.",
    new Point("Cites a name that is gone.", { see: () => gone() }),
  ],
});

export const bare_doc = new Document({ summary: "Unjustified prose", path: "docs/stale.md", when: drifting });
export const unplaced = new Guide({
  summary: "Guidance no situation asks for",
  title: "Unplaced",
  when: "Whenever it seems useful.",
});

export const absent = new Anchor({ summary: "Absent", file: "HAND.md" });
export const present = new Anchor({ summary: "Present", file: "HAND.md" });

export const unprintable = new Guide({ summary: "Holds what cannot be printed", title: "Unprintable", when: drifting });
export const broken_items = new Section({
  of: unprintable,
  summary: "Broken items",
  items: [
    drifting,
    new Unknown(),
    new Point("Cites a sentence.", { see: "the other guide" as any }),
    new Step("Explain it.", { how: new Unknown() as any }),
  ] as any,
});
