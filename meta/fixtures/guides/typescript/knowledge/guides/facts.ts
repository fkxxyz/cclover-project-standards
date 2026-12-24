import { Decision, Fact, Situation } from "../_meta/index.ts";
import { ordered } from "../needs.ts";

export const changing = new Situation({ summary: "An agent is about to change anything." });
export const releasing = new Situation({ summary: "An agent is about to cut a release." });

export const memory = new Fact({ summary: "A later session lacks the memory that made the repair worth noticing." });
export const manual_docs = new Decision({
  summary: "Human-read guides and release notes stay Markdown",
  because: [memory, ordered],
  options: ["Generate from objects"],
});
