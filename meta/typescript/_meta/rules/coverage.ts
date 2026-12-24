/** Coverage: every document, test and top-level path is named by the knowledge. */

import { field, fieldFactory } from "../core/fields.ts";
import { globMatch, isFile, normRel, projectFiles } from "../core/files.ts";
import { RESTS_ON, many, objects, registerClass, resolve, testsOf, type OneOrMany } from "../core/model.ts";
import { currentGraph } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { validateWhitelist, whitelistHit } from "./whitelist.ts";
import { Debt, type ReasonItem } from "../schema/architecture.ts";
import { GovernanceKind, Rule } from "../schema/governance.ts";

/** What must be registered even when no rule of the project asks for more. */
export const DOCUMENT_GLOB = "**/*.md";

/** The project files matching a glob that no object accounts for. */
export function unregistered(globs: readonly string[]): string[] {
  const covered = objects().flatMap((o) => o.coveredPaths());
  const exact = new Set(covered.filter((c) => !c.endsWith("/")));
  const prefixes = covered.filter((c) => c.endsWith("/"));
  return projectFiles().filter(
    (p) => globs.some((g) => globMatch(p, g)) && !exact.has(p) && !prefixes.some((pre) => p.startsWith(pre)),
  );
}

/** The unregistered Markdown files that no `EveryFileIsDocument` of the project looks at. */
export function unguardedDocuments(): string[] {
  const rules = objects().filter((o): o is EveryFileIsDocument => o instanceof EveryFileIsDocument);
  return unregistered([DOCUMENT_GLOB]).filter(
    (p) => !rules.some((r) => many(r.glob).some((g) => globMatch(p, g))),
  );
}

/** The top-level paths holding a project file that no module owns. */
export function unowned(exclude: readonly string[] = []): string[] {
  const graph = currentGraph();
  const loose = projectFiles()
    .filter((p) => !exclude.some((pat) => globMatch(p, pat)) && graph.owner(p) === null)
    .map((p) => p.split("/")[0]!);
  return [...new Set(loose)].sort(cmpStr);
}

/** The unowned paths of a project that declares no `EveryPathHasPart`, which is checked without one. */
export function unguardedPaths(): string[] {
  return objects().some((o) => o instanceof EveryPathHasPart) ? [] : unowned();
}

/** The code files no entry reaches and no `EveryFileIsUsed` of the project excuses. */
export function unusedCode(): string[] {
  const unused = currentGraph().unused();
  const excused = new Set<string>();
  for (const rule of objects()) {
    if (!(rule instanceof EveryFileIsUsed)) continue;
    for (const p of validateWhitelist(new Set(unused), rule.whitelist)[1]) excused.add(p);
  }
  return unused.filter((p) => !excused.has(p));
}

/** The exceptions to every code file being reached from an entry, which is checked without this rule: a project declares
 * it to whitelist a file with a `Decision` or `Debt`. */
export class EveryFileIsUsed extends Rule.with(
  {
    whitelist: fieldFactory<Record<string, ReasonItem>>(() => ({})),
  },
  {
    relations: { whitelist: RESTS_ON },
  },
) {
  static carried_reason = "Code nothing reaches is still read, searched and maintained.";
  static override class_kind: GovernanceKind | null = GovernanceKind.WORKFLOW;

  override check(): string[] {
    return validateWhitelist(new Set(currentGraph().unused()), this.whitelist)[0];
  }

  override warn(): string[] {
    const entries = Object.entries(this.whitelist);
    const debtItems = currentGraph()
      .unused()
      .filter((p) => entries.some(([target, reason]) => whitelistHit(p, target) && resolve(reason) instanceof Debt));
    if (!debtItems.length) return [];
    const noun = debtItems.length === 1 ? "file" : "files";
    return [`${debtItems.length} Debt-whitelisted unused ${noun}, first: ${debtItems.slice(0, 3).join(", ")}`];
  }
}
registerClass(EveryFileIsUsed);

export class EveryFileIsDocument extends Rule.with(
  {
    glob: field<OneOrMany<string>>(DOCUMENT_GLOB),
    whitelist: fieldFactory<Record<string, ReasonItem>>(() => ({})),
  },
  {
    relations: { whitelist: RESTS_ON },
  },
) {
  static carried_reason = "A document the knowledge does not name goes stale unnoticed and is still believed.";
  private _candidates(): string[] {
    return unregistered(many(this.glob));
  }

  override check(): string[] {
    const candidates = this._candidates();
    const [found, exempt] = validateWhitelist(new Set(candidates), this.whitelist);
    const loose = candidates.filter((p) => !exempt.has(p));
    if (loose.length) {
      const label = many(this.glob).join(", ");
      const noun = loose.length === 1 ? "file matches" : "files match";
      found.push(
        `${loose.length} ${noun} ${label} and no Document or Generated names them, first: ${loose.slice(0, 3).join(", ")}`,
      );
    }
    return found;
  }

  override warn(): string[] {
    const entries = Object.entries(this.whitelist);
    const debtItems = this._candidates().filter((p) =>
      entries.some(([target, reason]) => whitelistHit(p, target) && resolve(reason) instanceof Debt),
    );
    if (!debtItems.length) return [];
    const noun = debtItems.length === 1 ? "document" : "documents";
    return [`${debtItems.length} Debt-whitelisted ${noun}, first: ${debtItems.slice(0, 3).join(", ")}`];
  }
}
registerClass(EveryFileIsDocument);

export class EveryTestIsReferenced extends Rule.with(
  {
    glob: field<string>(),
    unmigrated: field<readonly string[]>([]),
  },
  {
  },
) {
  static carried_reason = "A test no claim names proves nothing anyone can retire it by, so the suite only grows.";
  static override class_kind: GovernanceKind | null = GovernanceKind.WORKFLOW;
  _matches(): Set<string> {
    return new Set(projectFiles().filter((p) => globMatch(p, this.glob)));
  }

  override entryFiles(): [string, readonly string[]] {
    return ["the test glob of", [...new Set([...this._matches(), ...super.entryFiles()[1]])].sort(cmpStr)];
  }

  private _named(): Set<string> {
    return new Set(objects().flatMap(testsOf).map((t) => normRel(t.split("::")[0]!)));
  }

  private _underUnmigrated(p: string): boolean {
    return this.unmigrated.some((u) => p === u || p.startsWith(u.replace(/\/+$/, "") + "/"));
  }

  override check(): string[] {
    const named = this._named();
    const loose = [...this._matches()]
      .filter((p) => !named.has(p) && !this._underUnmigrated(p))
      .sort(cmpStr);
    const found: string[] = loose.length
      ? [
          `${loose.length} test files match ${this.glob} and no claim names them, first: ${loose.slice(0, 3).join(", ")}`,
        ]
      : [];
    const rules = objects().filter((o): o is EveryTestIsReferenced => o instanceof EveryTestIsReferenced);
    if (rules.length && rules[0] === this) {
      const allowed = new Set<string>();
      for (const r of rules) {
        for (const m of r._matches()) allowed.add(m);
      }
      for (const o of objects()) {
        for (const t of testsOf(o)) {
          const p = normRel(t.split("::")[0]!);
          if (isFile(p) && !allowed.has(p)) {
            found.push(`test ${t} does not match any EveryTestIsReferenced glob`);
          }
        }
      }
    }
    return found;
  }

  override warn(): string[] {
    if (!this.unmigrated.length) return [];
    const named = this._named();
    const legacy = [...this._matches()].filter((p) => !named.has(p) && this._underUnmigrated(p));
    if (!legacy.length) return [];
    const n = legacy.length;
    return [`${n} test file${n !== 1 ? "s" : ""} under unmigrated still ${n !== 1 ? "lack" : "lacks"} a claim`];
  }
}
registerClass(EveryTestIsReferenced);

/** The exceptions to every top-level path belonging to a module, which is checked without this rule: a project declares it
 * to exclude paths or to whitelist one with a `Decision` or `Debt`. */
export class EveryPathHasPart extends Rule.with(
  {
    exclude: field<readonly string[]>([]),
    whitelist: fieldFactory<Record<string, ReasonItem>>(() => ({})),
  },
  {
    relations: { whitelist: RESTS_ON },
  },
) {
  static carried_reason = "A path no module owns is found by no one who asks what binds a change there.";
  static override class_kind: GovernanceKind | null = GovernanceKind.LAYOUT;

  override check(): string[] {
    const candidates = unowned(this.exclude);
    const [found, exempt] = validateWhitelist(new Set(candidates), this.whitelist);
    for (const top of candidates) {
      if (!exempt.has(top)) {
        found.push(`no module owns ${top}`);
      }
    }
    return found;
  }

  override warn(): string[] {
    const debtItems = unowned(this.exclude).filter((top) =>
      Object.entries(this.whitelist).some(
        ([target, reason]) => whitelistHit(top, target) && resolve(reason) instanceof Debt,
      ),
    );
    if (!debtItems.length) return [];
    const noun = debtItems.length === 1 ? "path" : "paths";
    return [`${debtItems.length} Debt-whitelisted unowned ${noun}, first: ${debtItems.slice(0, 3).join(", ")}`];
  }
}
registerClass(EveryPathHasPart);
