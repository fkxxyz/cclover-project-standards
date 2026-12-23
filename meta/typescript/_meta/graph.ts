/** Loads a package's objects into a graph of names, references and home modules. */

import { Element } from "./core/element.ts";
import { safeRealpath, toPosix } from "./core/files.ts";
import { KnowledgeObject, Relation, TRACE, relationsOf, resolve } from "./core/model.ts";
import { fail, pathMod } from "./core/node.ts";
import { ROOT, created } from "./core/runtime.ts";
import { cmpStr } from "./core/text.ts";
import { Module, above, rootOf } from "./schema/architecture.ts";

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

export class Graph {
  readonly naming: Array<[string, string]> = [];
  readonly nameOf = new Map<KnowledgeObject, string>();
  readonly objs: KnowledgeObject[];
  readonly edges = new Map<KnowledgeObject, Array<[string, Relation | undefined, KnowledgeObject]>>();
  readonly out = new Map<KnowledgeObject, KnowledgeObject[]>();
  readonly inn = new Map<KnowledgeObject, KnowledgeObject[]>();
  readonly near = new Map<KnowledgeObject, Set<KnowledgeObject>>();
  readonly home = new Map<KnowledgeObject, Module>();

  constructor(bound: Map<KnowledgeObject, string[]>, pkgEntryFile: string) {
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

    this._computeHomes(pkgEntryFile);
  }

  private _computeHomes(pkgEntryFile: string): void {
    const modules = this.objs.filter((o): o is Module => o instanceof Module);
    const owner = (absFile: string): Module | null => {
      if (!absFile) return null;
      const rel = toPosix(pathMod.relative(ROOT, safeRealpath(absFile)));
      if (rel.startsWith("..")) return null;
      let bestScore = 0;
      let bestMod: Module | null = null;
      for (const m of modules) {
        const s = m.owns(rel);
        if (s > bestScore) {
          bestScore = s;
          bestMod = m;
        }
      }
      return bestScore > 0 ? bestMod : null;
    };

    const rootOwner = owner(pkgEntryFile);
    for (const o of this.objs) {
      if (!(o instanceof Module)) {
        const mod = owner(o._homeFile);
        if (mod !== null && mod !== rootOwner) {
          this.home.set(o, mod);
        }
      }
    }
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

  find(name: string): KnowledgeObject {
    let hits = this.objs.filter((o) => this.nameOf.get(o) === name);
    if (!hits.length) {
      hits = this.objs.filter((o) => this.nameOf.get(o)!.endsWith("." + name));
    }
    if (hits.length !== 1) {
      fail(
        `${!hits.length ? "no object" : "ambiguous name"}: ${name}` +
          (hits.length ? ` (${hits.map((o) => this.nameOf.get(o)).join(", ")})` : ""),
      );
    }
    return hits[0]!;
  }
}
