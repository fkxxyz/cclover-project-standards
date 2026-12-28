import { Part } from "../part.ts";
import * as chained from "./chained.ts";

export const narrow = new Part({
  summary: "A narrow part whose rules name one file.",
  paths: [
    "src/narrow.py",
    "knowledge/narrow.py",
    "knowledge/narrow.ts",
    "knowledge/narrow_rules.py",
    "knowledge/narrow_rules.ts",
  ],
  entries: ["src/narrow.py"],
  depends_on: [() => chained.chained],
});
