import { Concept } from "./_meta/index.ts";
import { fast } from "./views.ts";

export const child_rule = new Concept({
  summary: "The child reads its file",
  rule: "The child reads src/child.py once.",
  because: [fast],
  why: "A second read would slow the child page.",
});
