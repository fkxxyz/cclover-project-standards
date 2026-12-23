import { Anchor, Document } from "../_meta/index.ts";
import * as facts from "./facts.ts";

export const hand = new Document({
  summary: "A hand-written rule",
  path: "HAND.md",
  when: facts.changing,
  because: facts.manual_docs,
});
export const the_rule = new Anchor({ summary: "The rule holds everywhere", file: "HAND.md" });
