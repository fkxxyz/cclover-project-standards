import * as needs from "../needs.ts";
import { Part } from "../part.ts";

export const chained = new Part({
  summary: "The part that reaches its leaf through a long chain of files.",
  paths: [
    "src/chain",
    "knowledge/chained.py",
    "knowledge/chained.ts",
    "knowledge/chain_rules.py",
    "knowledge/chain_rules.ts",
  ],
  entries: ["src/chain/step_40_a_long_name_for_the_chain_file_that_imports_the_next_one.py"],
  satisfies: [needs.chaining],
});
