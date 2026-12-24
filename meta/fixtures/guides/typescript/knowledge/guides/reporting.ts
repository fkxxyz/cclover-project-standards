import { Code, Command, Document, Page, Point, Principle, Section } from "../_meta/index.ts";
import { told_read } from "../needs.ts";
import * as facts from "./facts.ts";
import * as working from "./working.ts";

export const reporting = new Page({
  summary: "How to report, for a person.",
  title: "Reporting",
  serves: [told_read],
  path: "docs/reporting.md",
  when: facts.releasing,
  front: [
    ["name", "reporting"],
    ["description", "Use before each report."],
  ],
});

export const form = new Section({
  of: reporting,
  summary: "Form",
  items: [
    new Point("Lead with the outcome.", { see: () => working.order }),
    new Point("Each item stands alone.", { see: () => working.working }),
  ],
});

export const notes = new Document({
  summary: "Release notes",
  path: "docs/notes.md",
  when: [facts.changing, facts.releasing, "When a user asks what changed."],
  because: facts.manual_docs,
});

export const read = new Section({
  of: reporting,
  summary: "Read",
  items: [
    () => working.working,
    notes,
    new Command("git clone https://example.com/project"),
    new Command("python -m knowledge guide working"),
    new Code("python", ["import knowledge", "knowledge.render()"]),
  ],
});

export const why = new Section({
  of: reporting,
  summary: "Why",
  items: [
    new Principle("Later is nobody.", {
      because: ["The session holding the context is the cheapest moment to repair.", facts.memory],
      so: ["Put the repair to the user in the same message."],
      see: () => working.restraint,
    }),
    new Principle("A structure is sound when you can say why it cannot fail again.", {
      so: ["Absence of failure measures luck."],
    }),
  ],
});
