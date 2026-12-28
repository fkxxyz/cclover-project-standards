import { Module, Standard, field, pathExists } from "./_meta/index.ts";
import * as facts from "./guides/facts.ts";
import { followed, helped, ordered, told } from "./needs.ts";

export class Part extends Module.with({
  paths: field<readonly string[]>(),
}) {
  override check() {
    return this.paths.filter((p) => !pathExists(p)).map((p) => `path does not exist: ${p}`);
  }

  override owns(path: string) {
    let best = 0;
    for (const p of this.paths) {
      if ((path === p || path.startsWith(p + "/")) && p.length > best) {
        best = p.length;
      }
    }
    return best;
  }
}

const pkg = new Part({ summary: "Holds the knowledge package", paths: ["knowledge"], satisfies: [ordered, helped, told] });
export { pkg as package };
export const guidance = new Part({ summary: "Writes the guides", paths: ["knowledge/guides", "docs"], satisfies: [ordered] });
export const first = new Standard({
  summary: "Briefing first",
  rule: "Read the briefing before anything else.",
  because: [facts.memory, followed],
  why: "A session that searches first reads the guides after acting on a picture it assembled itself.",
});
