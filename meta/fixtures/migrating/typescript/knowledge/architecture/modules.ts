import {
  Concept,
  Debt,
  Decision,
  Document,
  Evidence,
  EveryFileIsDocument,
  EveryTestIsReferenced,
  Node,
} from "../_meta.ts";
import * as requirements from "../requirements.ts";
import { Customer, Directory } from "../types.ts";
import { monolith, sell } from "./goals.ts";

export const latency = new Evidence({
  summary: "A page renders in 120 ms on one core",
  material: "docs/measure.md",
});
export const server_side = new Decision({
  summary: "Pages are rendered on the server",
  because: [sell, latency, monolith],
  options: ["render in the browser"],
});
export const cache = new Concept({
  summary: "Reads go through a cache",
  rule: "A module reads the catalogue only through the cache.",
  because: [() => requirements.fast],
});
export const web = new Directory({
  summary: "Serves pages to shoppers",
  directory: "src/web",
  because: [server_side, cache],
});
export const shopper = new Customer({ summary: "A person who buys", uses: [web] });
export const cart = new Directory({
  summary: "Keeps a shopper's cart",
  directory: "src/web",
  parent: web,
});
export const store = new Directory({
  summary: "Keeps the catalogue",
  directory: "src/store",
  because: [cache],
});
export const host = new Node({ summary: "The machine that runs the application", runs: [web] });
export const guide = new Document({
  summary: "How the shop is operated",
  path: "docs/guide.md",
  when: "before starting the application",
  because: server_side,
});
export const migration_debt = new Debt({
  summary: "Migrate legacy arc42 prose to knowledge objects",
  concerns: [web],
});
export const every_doc = new EveryFileIsDocument({
  summary: "Every file under docs is named by an object",
  glob: "docs/*.md",
  because: [() => requirements.searches_miss],
});
export const every_test = new EveryTestIsReferenced({
  summary: "Every test file is named by a claim",
  glob: "tests/**/test_*.py",
  unmigrated: ["tests/legacy"],
  because: [() => requirements.searches_miss],
});
export const runtime = new Document({
  summary: "How the parts interact",
  path: "docs/runtime",
  when: "before changing a flow",
  because: migration_debt,
  unmigrated: [6],
});
export const debts = new Document({
  summary: "The known costs",
  path: "docs/debts.md",
  when: "before choosing work",
  because: migration_debt,
  unmigrated: [11],
});
export const glossary = new Document({
  summary: "What the words mean",
  path: "docs/glossary.md",
  when: "meeting an unknown word",
  because: migration_debt,
  unmigrated: [12],
});
