/** Size limits on files and directories. */

import { field, fieldFactory } from "../core/fields.ts";
import { globMatch, normRel, projectFiles, readText } from "../core/files.ts";
import { RESTS_ON, objects, registerClass } from "../core/model.ts";
import { scanned } from "../core/runtime.ts";
import { Oversize } from "../core/values.ts";
import { checkLimit, checkRatchet, warnOverLimit } from "./whitelist.ts";
import { type ReasonItem } from "../schema/architecture.ts";
import { Generated } from "../schema/documents.ts";
import { GovernanceKind, Rule } from "../schema/governance.ts";

function countPythonSplitlines(text: string): number {
  if (text.length === 0) return 0;
  const lines = text.split(/\r\n|\r|\n/);
  if (lines[lines.length - 1] === "") lines.pop();
  return lines.length;
}

// Files matching `globs` stay within the maximum unless a Decision says the size is right or `Oversize` carries it as a shrinking debt.
export class FileLineLimit extends Rule.with(
  {
    globs: field<readonly string[]>(),
    warn_lines: field<number>(500),
    max_lines: field<number | null>(800),
    exclude: field<readonly string[]>([]),
    whitelist: fieldFactory<Record<string, ReasonItem | Oversize>>(() => ({})),
  },
  {
    relations: { whitelist: RESTS_ON },
    class_reason:
      "A long file loads unrelated code into every change that touches it, so its size is capped and an exception names its own reason, and a size carried as debt never grows.",
  },
) {
  static override class_kind: GovernanceKind | null = GovernanceKind.WORKFLOW;
  private _scan(): Array<[string, number]> {
    return scanned(this, () => this._count());
  }

  private _count(): Array<[string, number]> {
    const generated = new Set(
      objects()
        .filter((o): o is Generated => o instanceof Generated)
        .map((o) => normRel(o.path)),
    );
    const hits: Array<[string, number]> = [];
    for (const p of projectFiles()) {
      if (generated.has(p) || this.exclude.some((pat) => globMatch(p, pat))) continue;
      if (!this.globs.some((pat) => globMatch(p, pat))) continue;
      hits.push([p, countPythonSplitlines(readText(p))]);
    }
    return hits;
  }

  override check(): string[] {
    return checkRatchet(new Map(this._scan()), this.warn_lines, this.max_lines, this.whitelist);
  }

  override warn(): string[] {
    const reasons = Object.fromEntries(
      Object.entries(this.whitelist).map(([t, e]) => [t, e instanceof Oversize ? e.debt : e]),
    );
    return warnOverLimit(this._scan(), this.warn_lines, this.max_lines, reasons, "file", "files", "lines");
  }
}
registerClass(FileLineLimit);

export class DirectoryFileLimit extends Rule.with(
  {
    warn_files: field<number>(12),
    max_files: field<number | null>(20),
    exclude: field<readonly string[]>([]),
    whitelist: fieldFactory<Record<string, ReasonItem>>(() => ({})),
  },
  {
    relations: { whitelist: RESTS_ON },
    class_reason:
      "A flat directory hides module boundaries and forces broad scans, so its entries are capped and an exception names its own reason.",
  },
) {
  static override class_kind: GovernanceKind | null = GovernanceKind.LAYOUT;
  private _scan(): Array<[string, number]> {
    return scanned(this, () => this._count());
  }

  private _count(): Array<[string, number]> {
    const generated = new Set(
      objects()
        .filter((o): o is Generated => o instanceof Generated)
        .map((o) => normRel(o.path)),
    );
    const entries = new Map<string, Set<string>>();
    for (const p of projectFiles()) {
      if (generated.has(p) || this.exclude.some((pat) => globMatch(p, pat))) continue;
      const parts = p.split("/");
      for (let i = 0; i < parts.length; i++) {
        const parent = i === 0 ? "." : parts.slice(0, i).join("/");
        if (parent !== "." && this.exclude.some((pat) => globMatch(parent, pat))) {
          break;
        }
        let set = entries.get(parent);
        if (!set) {
          set = new Set();
          entries.set(parent, set);
        }
        set.add(parts[i]!);
      }
    }
    const hits: Array<[string, number]> = [];
    for (const [d, children] of entries.entries()) {
      if (children.size > this.warn_files || (this.max_files !== null && children.size > this.max_files)) {
        hits.push([d, children.size]);
      }
    }
    return hits;
  }

  override check(): string[] {
    return checkLimit(
      this._scan(),
      this.max_files,
      this.whitelist,
      (d, n, m) => `${d} has ${n} entries, over ${m}: split into subdirectories or whitelist with a Decision or Debt`,
    );
  }

  override warn(): string[] {
    return warnOverLimit(
      this._scan(),
      this.warn_files,
      this.max_files,
      this.whitelist,
      "directory",
      "directories",
      "entries",
    );
  }
}
registerClass(DirectoryFileLimit);
