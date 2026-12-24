import { Document, EveryFileIsDocument, EveryPathHasPart } from "../_meta/index.ts";
import * as requirements from "../requirements.ts";
import { server_side } from "../architecture/modules.ts";

export const guide = new Document({
  summary: "How to run the shop",
  path: "docs/guide.md",
  when: "before starting the application",
  because: server_side,
});
export const every_doc = new EveryFileIsDocument({
  summary: "Every file under docs is named by an object",
  glob: "docs/*.md",
  because: [() => requirements.unnamed_unread, () => requirements.checkout],
});
export const every_path = new EveryPathHasPart({
  summary: "Every top-level path belongs to a module",
  exclude: ["AGENTS.md", "docs/**", "knowledge/**", "tests/**"],
  because: [() => requirements.unnamed_unread, () => requirements.checkout],
});
