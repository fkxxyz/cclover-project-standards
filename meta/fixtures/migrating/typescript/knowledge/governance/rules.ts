import { Document, EveryFileIsDocument, EveryPathHasPart, EveryTestIsReferenced } from "../_meta/index.ts";
import * as requirements from "../requirements.ts";
import { migration_debt, server_side } from "../architecture/modules.ts";

export const guide = new Document({
  summary: "How the shop is operated",
  path: "docs/guide.md",
  when: "before starting the application",
  because: server_side,
});
export const every_doc = new EveryFileIsDocument({
  summary: "Every file under docs is named by an object",
  glob: "docs/*.md",
  because: [() => requirements.searches_miss, () => requirements.ordered],
});
export const every_test = new EveryTestIsReferenced({
  summary: "Every test file is named by a claim",
  glob: "tests/**/test_*.py",
  unmigrated: ["tests/legacy"],
  because: [() => requirements.searches_miss, () => requirements.ordered],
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
export const every_path = new EveryPathHasPart({
  summary: "Every top-level path belongs to a module",
  exclude: ["docs/**", "knowledge/**", "src/**", "tests/**"],
  because: [() => requirements.searches_miss, () => requirements.ordered],
});
