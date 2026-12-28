import { Concept } from "./_meta/index.ts";
import { fact } from "./views.ts";

export const bare_rule = new Concept({
  summary: "The bare part logs",
  rule: "The bare part logs src/bare.py.",
  because: [fact],
  why: "The log keeps a record the fact cannot.",
});
