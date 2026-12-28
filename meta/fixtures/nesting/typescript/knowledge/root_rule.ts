import { Concept } from "./_meta/index.ts";
import { quick } from "./views.ts";

export const shared_rule = new Concept({
  summary: "Every part reads its file once",
  rule: "Every part reads src/part.py once before it answers.",
  because: [quick],
});
