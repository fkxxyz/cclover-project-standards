import { Decision, Fact, Rejected, Situation } from "../_meta/index.ts";
import { followed } from "../needs.ts";

export const changing = new Situation({ summary: "An agent is about to change anything." });
export const releasing = new Situation({ summary: "An agent is about to cut a release." });

export const memory = new Fact({ summary: "A later session lacks the memory that made the repair worth noticing." });
export const manual_docs = new Decision({
  summary: "Human-read guides and release notes stay Markdown",
  because: [memory, followed],
  why: "Without it a later session rewrites a guide a person already read, because no session remembers making it.",
  options: [
    new Rejected(
      "Generate from objects",
      "A generated guide reads as a list of objects, not as words a person reads.",
    ),
  ],
});
