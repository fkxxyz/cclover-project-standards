import { Concept } from "./_meta/index.ts";
import { quick } from "./views.ts";

export const part_rule = new Concept({
  summary: "The part answers quickly",
  rule: "The part answers src/part.py queries from memory.",
  because: [quick],
});
