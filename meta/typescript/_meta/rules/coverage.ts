/** Coverage: every document, test and top-level path is named by the knowledge. */

import { field, fieldFactory } from "../core/fields.ts";
import { globMatch, isFile, normRel, projectFiles } from "../core/files.ts";
import { RESTS_ON, many, objects, registerClass, testsOf, type OneOrMany } from "../core/model.ts";
import { currentGraph, scanned } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { validateWhitelist } from "./whitelist.ts";
import { Module, above, type ReasonItem } from "../schema/architecture.ts";
import { Generated, sectionsOf } from "../schema/documents.ts";
import { GovernanceKind, Rule } from "../schema/governance.ts";
import * as control from "../schema/control.ts";

/** What must be registered even when no rule of the project asks for more. */
export const DOCUMENT_GLOB = "**/*.md";
/** Recursive non-generated files above which a module needs guide sections. */
export const DEFAULT_GUIDE_FILES = 20;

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
 * it to whitelist a file with a `Decision`. */
export class EveryFileIsUsed extends Rule.with(
  {
    whitelist: fieldFactory<Record<string, ReasonItem>>(() => ({})),
  },
  {
    relations: { whitelist: RESTS_ON },
  },
) {
  static own_need = control.nothing_unused;
  static override class_kind: GovernanceKind | null = GovernanceKind.WORKFLOW;

  override check(): string[] {
    return validateWhitelist(new Set(currentGraph().unused()), this.whitelist)[0];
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
  static own_need = control.knowledge_true;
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
}
registerClass(EveryFileIsDocument);

export class EveryTestIsReferenced extends Rule.with(
  {
    glob: field<string>(),
  },
  {
  },
) {
  static own_need = control.proofs_anchored;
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

  override check(): string[] {
    const named = this._named();
    const loose = [...this._matches()].filter((p) => !named.has(p)).sort(cmpStr);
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
}
registerClass(EveryTestIsReferenced);

/** Count of non-generated tracked files owned by each module or any descendant below it. */
export function recursiveFileCounts(exclude: readonly string[] = []): Map<Module, number> {
  return scanned(`module_files:${exclude.join(",")}`, () => {
    const graph = currentGraph();
    const generated = new Set(
      objects()
        .filter((o): o is Generated => o instanceof Generated)
        .map((o) => normRel(o.path)),
    );
    const totals = new Map<Module, number>();
    for (const path of projectFiles()) {
      // The copied meta-code is not the project's to document.
      if (generated.has(path) || path.startsWith("knowledge/_meta/") || exclude.some((pat) => globMatch(path, pat))) continue;
      const owner = graph.owner(path);
      if (owner === null) continue;
      totals.set(owner, (totals.get(owner) ?? 0) + 1);
      for (const whole of above(owner)) {
        totals.set(whole, (totals.get(whole) ?? 0) + 1);
      }
    }
    return totals;
  });
}

/** Large modules without guide sections in a project that declares no `EveryLargeModuleHasGuide`. */
export function unguardedLargeModules(): Array<[string, string]> {
  if (objects().some((o) => o instanceof EveryLargeModuleHasGuide)) return [];
  const graph = currentGraph();
  const counts = recursiveFileCounts();
  return graph.modules
    .filter((m) => (counts.get(m) ?? 0) > DEFAULT_GUIDE_FILES && sectionsOf(m).length === 0)
    .map((m): [string, string] => [
      graph.nameOf.get(m)!,
      `has ${counts.get(m)} files, over ${DEFAULT_GUIDE_FILES}, and no guide sections: add Section(of=...) citing code with Source, or whitelist it in EveryLargeModuleHasGuide with a Decision`,
    ]);
}

/** Every module with more than `max_files` recursive non-generated files carries guide sections citing its code unless
 * whitelisted with a `Decision`. */
export class EveryLargeModuleHasGuide extends Rule.with(
  {
    max_files: field<number>(DEFAULT_GUIDE_FILES),
    exclude: field<readonly string[]>([]),
    whitelist: fieldFactory<Record<string, ReasonItem>>(() => ({})),
  },
  {
    relations: { whitelist: RESTS_ON },
  },
) {
  static own_need = control.found_directly;
  static override class_kind: GovernanceKind | null = GovernanceKind.KNOWLEDGE;

  override check(): string[] {
    const graph = currentGraph();
    const counts = recursiveFileCounts(this.exclude);
    const active = new Map<string, number>();
    for (const m of graph.modules) {
      const n = counts.get(m) ?? 0;
      if (n > this.max_files && sectionsOf(m).length === 0) {
        active.set(graph.nameOf.get(m)!, n);
      }
    }
    const [found, exempt] = validateWhitelist(new Set(active.keys()), this.whitelist);
    for (const name of [...active.keys()].sort(cmpStr)) {
      if (!exempt.has(name)) {
        found.push(
          `${name} has ${active.get(name)} files, over ${this.max_files}, and no guide sections: add Section(of=...) citing code with Source, or whitelist it with a Decision`,
        );
      }
    }
    return found;
  }
}
registerClass(EveryLargeModuleHasGuide);

/** The exceptions to every top-level path belonging to a module, which is checked without this rule: a project declares it
 * to exclude paths or to whitelist one with a `Decision`. */
export class EveryPathHasPart extends Rule.with(
  {
    exclude: field<readonly string[]>([]),
    whitelist: fieldFactory<Record<string, ReasonItem>>(() => ({})),
  },
  {
    relations: { whitelist: RESTS_ON },
  },
) {
  static own_need = control.found_directly;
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
}
registerClass(EveryPathHasPart);
