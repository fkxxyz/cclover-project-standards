/** The graph of a package's objects: their names, references and home modules, and the queries over them. */

import { Element } from "./core/element.ts";
import { projectFiles, safeRealpath, toPosix } from "./core/files.ts";
import { codeFiles, imported } from "./core/imports.ts";
import { KnowledgeObject, Relation, TRACE, relationsOf, resolve } from "./core/model.ts";
import { fail, pathMod } from "./core/node.ts";
import { PACKAGE, ROOT, caching, created, scanned, type LoadedGraph } from "./core/runtime.ts";
import { cmpStr } from "./core/text.ts";
import { Module, above, rootOf } from "./schema/architecture.ts";
import { Guide, Page, isGovernanceObject } from "./schema/documents.ts";
import { Criterion, Premise, Story } from "./schema/requirements.ts";

function* walkLinks(
  value: unknown,
  relation: Relation | undefined,
): Generator<[Relation | undefined, KnowledgeObject]> {
  const resolved = resolve(value);
  if (resolved instanceof KnowledgeObject) {
    yield [relation, resolved];
  } else if (resolved instanceof Element) {
    const cls = resolved.constructor as typeof Element;
    const own = relationsOf(cls);
    for (const fName of Object.keys(cls.ownSchema)) {
      yield* walkLinks((resolved as unknown as Record<string, unknown>)[fName], own[fName]);
    }
  } else if (Array.isArray(resolved) || resolved instanceof Set) {
    for (const item of resolved) {
      yield* walkLinks(item, relation);
    }
  } else if (resolved instanceof Map) {
    for (const item of resolved.values()) {
      yield* walkLinks(item, relation);
    }
  } else if (resolved && typeof resolved === "object") {
    for (const item of Object.values(resolved)) {
      yield* walkLinks(item, relation);
    }
  }
}

export class Graph implements LoadedGraph {
  readonly naming: Array<[string, string]> = [];
  readonly nameOf = new Map<KnowledgeObject, string>();
  readonly objs: KnowledgeObject[];
  readonly edges = new Map<KnowledgeObject, Array<[string, Relation | undefined, KnowledgeObject]>>();
  readonly out = new Map<KnowledgeObject, KnowledgeObject[]>();
  readonly inn = new Map<KnowledgeObject, KnowledgeObject[]>();
  readonly near = new Map<KnowledgeObject, Set<KnowledgeObject>>();
  readonly home = new Map<KnowledgeObject, Module>();
  readonly modules: Module[];

  /** `bound` gives each object the names it is bound to; `entryFile` is the knowledge package's own file. */
  constructor(bound: Map<KnowledgeObject, string[]>, entryFile: string) {
    for (const obj of created() as KnowledgeObject[]) {
      const names = [...(bound.get(obj) ?? [])].sort(cmpStr);
      if (names.length === 1) {
        this.nameOf.set(obj, names[0]!);
        continue;
      }
      const fallback =
        names.length === 0 ? `<unnamed ${obj.constructor.name}: ${obj.summary.slice(0, 30)}>` : names[0]!;
      this.nameOf.set(obj, fallback);
      this.naming.push([
        fallback,
        names.length === 0 ? "bound to no name in the package" : `bound to several names: ${names.join(", ")}`,
      ]);
    }
    this.naming.sort((a, b) => cmpStr(a[0], b[0]) || cmpStr(a[1], b[1]));
    this.objs = [...this.nameOf.keys()].sort((a, b) => {
      const aUnbound = bound.has(a) ? 0 : 1;
      const bUnbound = bound.has(b) ? 0 : 1;
      return aUnbound - bUnbound || cmpStr(this.nameOf.get(a)!, this.nameOf.get(b)!);
    });

    for (const o of this.objs) {
      const declared = relationsOf(o.constructor);
      const links: Array<[string, Relation | undefined, KnowledgeObject]> = [];
      for (const [k, v] of Object.entries(o)) {
        if (k.startsWith("_")) continue;
        let found: Array<[string, Relation | undefined, KnowledgeObject]>;
        try {
          found = [];
          for (const [r, t] of walkLinks(v, declared[k])) {
            if (this.nameOf.has(t)) found.push([k, r, t]);
          }
        } catch (err: unknown) {
          const e = err as { constructor?: { name?: string }; message?: string };
          const eName = e?.constructor?.name ?? "Error";
          const eMsg = e?.message ?? String(err);
          this.naming.push([this.nameOf.get(o)!, `${k}: a reference does not resolve: ${eName}: ${eMsg}`]);
          continue;
        }
        if (found.some(([, r]) => r === undefined)) {
          this.naming.push([
            this.nameOf.get(o)!,
            `${k}: holds objects, but ${o.constructor.name} declares no relation for it in \`relations\``,
          ]);
        }
        links.push(...found);
      }
      this.edges.set(o, links);
    }

    for (const o of this.objs) {
      const uniqueTargets: KnowledgeObject[] = [];
      const seen = new Set<KnowledgeObject>();
      for (const [, , t] of this.edges.get(o)!) {
        if (!seen.has(t)) {
          seen.add(t);
          uniqueTargets.push(t);
        }
      }
      this.out.set(o, uniqueTargets);
      this.inn.set(o, []);
      this.near.set(o, new Set());
    }

    for (const o of this.objs) {
      for (const r of this.out.get(o)!) {
        this.inn.get(r)!.push(o);
      }
      for (const [, relation, r] of this.edges.get(o)!) {
        if (relation !== TRACE) {
          this.near.get(o)!.add(r);
          this.near.get(r)!.add(o);
        }
      }
    }

    this.modules = this.objs.filter((o) => o instanceof Module);
    this._computeHomes(entryFile);
  }

  private _computeHomes(entryFile: string): void {
    const ofFile = (absFile: string): Module | null => {
      if (!absFile) return null;
      const rel = toPosix(pathMod.relative(ROOT, safeRealpath(absFile)));
      return rel.startsWith("..") ? null : this.owner(rel);
    };

    const rootOwner = ofFile(entryFile);
    for (const o of this.objs) {
      if (!(o instanceof Module)) {
        const mod = ofFile(o.definedIn());
        if (mod !== null && mod !== rootOwner) {
          this.home.set(o, mod);
        }
      }
    }
  }

  /** Every file in use: an entry with why it is one, any other with the file that loads it, found breadth first. */
  private _reached(): Map<string, [string | null, string]> {
    return scanned("reached", () => {
      const prefix = toPosix(pathMod.relative(ROOT, PACKAGE)) + "/";
      const why = new Map<string, [string | null, string]>();
      for (const p of projectFiles()) {
        if (p.startsWith(prefix)) why.set(p, [null, "the knowledge package"]);
      }
      for (const o of this.objs) {
        const [how, paths] = o.entryFiles();
        for (const p of paths) {
          if (!why.has(p)) why.set(p, [null, `${how} ${this.nameOf.get(o)}`]);
        }
      }
      // a map visits what is added while it is walked, in the order added
      for (const [p] of why) {
        for (const target of imported(p)) {
          if (!why.has(target)) why.set(target, [p, ""]);
        }
      }
      return why;
    });
  }

  unused(): string[] {
    return caching(() => {
      const reached = this._reached();
      return [...codeFiles().keys()].filter((p) => !reached.has(p));
    });
  }

  /** How an entry reaches a code file, or that none does; null for a file whose use is not checked. */
  /** How an entry reaches a code file, or that none does; null for a file whose use is not checked. `folded` keeps the
   * first and the last file of the chain, with how many hops it has. */
  usedBecause(path: string, folded = false): string | null {
    return caching(() => {
      if (!codeFiles().has(path)) return null;
      const reached = this._reached();
      if (!reached.has(path)) return "used: no, nothing uses it";
      const chain = [path];
      for (let before = reached.get(path)![0]; before !== null; before = reached.get(before)![0]) chain.unshift(before);
      chain[0] = `${chain[0]} (${reached.get(chain[0]!)![1]})`;
      if (folded && chain.length > 2) {
        return `used: ${chain[0]} > ${chain[chain.length - 1]} (${chain.length - 1} hops)`;
      }
      return `used: ${chain.join(" > ")}`;
    });
  }

  owner(path: string): Module | null {
    let best: Module | null = null;
    let bestScore = 0;
    for (const m of this.modules) {
      if (m.owns(path) > bestScore) {
        bestScore = m.owns(path);
        best = m;
      }
    }
    return best;
  }

  /** The architectural objects that touch no module, which belong to the whole system. */
  /** The guides and pages whose `serves` names the story or one of its criteria. */
  guidesOf(story: Story): Array<Guide | Page> {
    const named = new Set<KnowledgeObject>([
      story,
      ...(this.inn.get(story) ?? []).filter((o) => o instanceof Criterion && resolve(o.of) === story),
    ]);
    return this.objs.filter(
      (o): o is Guide | Page =>
        (o instanceof Guide || o instanceof Page) &&
        (this.edges.get(o) ?? []).some(([f, , t]) => f === "serves" && named.has(t)),
    );
  }

  systemMembers(): KnowledgeObject[] {
    return this.objs.filter((o) => !this.areas(o).length && !(o instanceof Premise) && !isGovernanceObject(o));
  }

  touching(obj: KnowledgeObject): Module[] {
    const nearMods = [...(this.near.get(obj) ?? [])]
      .filter((m): m is Module => m instanceof Module)
      .sort((a, b) => cmpStr(this.nameOf.get(a)!, this.nameOf.get(b)!));
    const h = this.home.get(obj);
    return h ? [...nearMods, h] : nearMods;
  }

  areas(obj: KnowledgeObject): Module[] {
    if (obj instanceof Module) return [rootOf(obj)];
    const roots = new Set<Module>(this.touching(obj).map(rootOf));
    return [...roots].sort((a, b) => cmpStr(this.nameOf.get(a)!, this.nameOf.get(b)!));
  }

  within(area: Module): Set<Module> {
    const out = new Set<Module>();
    for (const o of this.objs) {
      if (o instanceof Module && (o === area || above(o).includes(area))) {
        out.add(o);
      }
    }
    return out;
  }

  members(area: Module): KnowledgeObject[] {
    const inside = this.within(area);
    return this.objs.filter((o) =>
      o instanceof Module ? inside.has(o) : this.touching(o).some((m) => inside.has(m)),
    );
  }

  matches(name: string): KnowledgeObject[] {
    let hits = this.objs.filter((o) => this.nameOf.get(o) === name);
    if (!hits.length) {
      hits = this.objs.filter((o) => this.nameOf.get(o)!.endsWith("." + name));
    }
    if (!hits.length) {
      hits = this.objs.filter((o) => {
        const rule = (o as unknown as { rule?: unknown }).rule;
        return (
          o.summary.includes(name) ||
          (typeof rule === "string" && rule.includes(name)) ||
          o.binding().some((line) => line.includes(name))
        );
      });
    }
    return hits;
  }

  find(name: string): KnowledgeObject {
    const hits = this.matches(name);
    if (hits.length !== 1) {
      fail(
        `${!hits.length ? "no object" : "ambiguous name"}: ${name}` +
          (hits.length ? ` (${hits.map((o) => this.nameOf.get(o)).join(", ")})` : ""),
      );
    }
    return hits[0]!;
  }
}
