/** Coverage: every document, test and top-level path is named by the knowledge. */

import { field, fieldFactory } from "../core/fields.ts";
import { globMatch, isFile, normRel, projectFiles, walkFiles } from "../core/files.ts";
import { KnowledgeObject, RESTS_ON, many, objects, registerClass, resolve, type OneOrMany } from "../core/model.ts";
import { ROOT } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { validateWhitelist, whitelistHit } from "./whitelist.ts";
import { Concept, Constraint, Debt, Decision, Module, Scenario, type ReasonItem } from "../schema/architecture.ts";
import { unregistered } from "../schema/documents.ts";
import { GovernanceKind, Rule } from "../schema/governance.ts";
import { Criterion, Quality } from "../schema/requirements.ts";

export class EveryFileIsDocument extends Rule.with(
  {
    glob: field<OneOrMany<string>>("**/*.md"),
    whitelist: fieldFactory<Record<string, ReasonItem>>(() => ({})),
  },
  {
    relations: { whitelist: RESTS_ON },
    class_reason:
      "A Markdown file no object names is prose nothing checks, so it drifts from the code while later sessions trust it.",
  },
) {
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

const TESTED = [Criterion, Quality, Constraint, Scenario, Concept, Decision, Rule] as const;

function isTestedObject(o: KnowledgeObject): o is KnowledgeObject & { readonly tests: readonly string[] } {
  return TESTED.some((cls) => o instanceof cls);
}

export class EveryTestIsReferenced extends Rule.with(
  {
    glob: field<string>(),
    unmigrated: field<readonly string[]>([]),
  },
  {
    class_reason:
      "A test that proves no stated claim cannot leave with a claim, so tests only accumulate and nothing says what each one guards.",
  },
) {
  static override class_kind: GovernanceKind | null = GovernanceKind.WORKFLOW;
  _matches(): Set<string> {
    const all = walkFiles(ROOT, true);
    return new Set(all.filter((p) => globMatch(p, this.glob)));
  }

  private _underUnmigrated(p: string): boolean {
    return this.unmigrated.some((u) => p === u || p.startsWith(u.replace(/\/+$/, "") + "/"));
  }

  override check(): string[] {
    const named = new Set<string>();
    for (const o of objects()) {
      if (isTestedObject(o)) {
        for (const t of o.tests) {
          named.add(normRel(t.split("::")[0]!));
        }
      }
    }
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
        if (isTestedObject(o)) {
          for (const t of o.tests) {
            const p = normRel(t.split("::")[0]!);
            if (isFile(p) && !allowed.has(p)) {
              found.push(`test ${t} does not match any EveryTestIsReferenced glob`);
            }
          }
        }
      }
    }
    return found;
  }

  override warn(): string[] {
    if (!this.unmigrated.length) return [];
    const named = new Set<string>();
    for (const o of objects()) {
      if (isTestedObject(o)) {
        for (const t of o.tests) {
          named.add(normRel(t.split("::")[0]!));
        }
      }
    }
    const legacy = [...this._matches()].filter((p) => !named.has(p) && this._underUnmigrated(p));
    if (!legacy.length) return [];
    const n = legacy.length;
    return [`${n} test file${n !== 1 ? "s" : ""} under unmigrated still ${n !== 1 ? "lack" : "lacks"} a claim`];
  }
}
registerClass(EveryTestIsReferenced);

export class EveryPathHasPart extends Rule.with(
  {
    exclude: field<readonly string[]>([]),
    whitelist: fieldFactory<Record<string, ReasonItem>>(() => ({})),
  },
  {
    relations: { whitelist: RESTS_ON },
    class_reason:
      "Every tracked top-level path belongs to a declared module or whitelisted exception so files cannot drift outside the map.",
  },
) {
  static override class_kind: GovernanceKind | null = GovernanceKind.LAYOUT;

  private _unowned(): string[] {
    const modules = objects().filter((o): o is Module => o instanceof Module);
    const loose = new Set<string>();
    for (const p of projectFiles()) {
      if (this.exclude.some((pat) => globMatch(p, pat))) continue;
      if (!modules.some((m) => m.owns(p) > 0)) {
        loose.add(p.split("/")[0]!);
      }
    }
    return [...loose].sort(cmpStr);
  }

  override check(): string[] {
    const candidates = this._unowned();
    const [found, exempt] = validateWhitelist(new Set(candidates), this.whitelist);
    for (const top of candidates) {
      if (!exempt.has(top)) {
        found.push(`no module owns ${top}`);
      }
    }
    return found;
  }

  override warn(): string[] {
    const debtItems = this._unowned().filter((top) =>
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
