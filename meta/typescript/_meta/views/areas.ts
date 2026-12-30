/**
 * A module as one node: its header, its actors, its requirements as a numbered tree, its counted objects and parts;
 * `where` names the file, the modules of its chain and the rules that name it, and `area` and `where` open each
 * numbered requirement.
 */

import { KnowledgeObject, classes, resolve } from "../core/model.ts";
import { fail } from "../core/node.ts";
import { NODE_LIMIT, runnerCommand, scanned } from "../core/runtime.ts";
import { charLength, cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { Actor, Debt, Module, Scenario, above } from "../schema/architecture.ts";
import { Section, composeModule, guideArg, guideDirectory } from "../schema/documents.ts";
import { Feature, Need, Story } from "../schema/requirements.ts";
import { childrenOf, criteriaOf, needsUnder, reached, rootOf, satisfied, storiesUnder, text } from "./needs.ts";
import { ruleLines, rulesLines } from "./rules.ts";
import { type Entries, node as treeNode } from "./tree.ts";

export const NAMELESS = "(whole system)";
const NUMBER = /^\d+(?:\.\d+)*$/; // a numbered requirement of a node: `1`, or `1.2` beneath it

function count(n: number, noun: string, plural = ""): string {
  return `${n} ${n === 1 ? noun : plural || noun + "s"}`;
}

function cascades(obj: KnowledgeObject): boolean {
  return (obj.constructor as typeof KnowledgeObject).cascades;
}

function isRuleItem(o: KnowledgeObject): boolean {
  return !(o instanceof Need || o instanceof Module || o instanceof Actor || o instanceof Section);
}
function rulesOf(objs: KnowledgeObject[]): KnowledgeObject[] {
  return objs.filter((o) => isRuleItem(o) && cascades(o));
}
function countedOf(objs: KnowledgeObject[]): KnowledgeObject[] {
  return objs.filter((o) => isRuleItem(o) && !cascades(o));
}

function stringsOf(obj: KnowledgeObject): string[] {
  const out = [obj.summary, ...obj.prose(), ...obj.binding()];
  for (const [key, value] of Object.entries(obj)) {
    if (key.startsWith("_")) continue;
    if (typeof value === "string") out.push(value);
    else if (Array.isArray(value)) out.push(...value.filter((v): v is string => typeof v === "string"));
  }
  return out;
}

/** Whether the printed lines stay within the node limit. */
function fits(lines: readonly string[]): boolean {
  return charLength(lines.join("\n")) <= NODE_LIMIT;
}

function byClass(objs: KnowledgeObject[]): Array<[string, KnowledgeObject[]]> {
  const groups = new Map<string, KnowledgeObject[]>();
  for (const obj of objs) groups.set(obj.constructor.name, [...(groups.get(obj.constructor.name) ?? []), obj]);
  return [...groups].sort((a, b) => cmpStr(a[0], b[0]));
}

/** A module list folded to counts by the modules' parent name, for a node that would not fit the limit. */
function folded(graph: Graph, label: string, modules: Module[], tail: string): string {
  const groups = new Map<string, number>();
  for (const m of modules) {
    const name = graph.nameOf.get(m)!;
    const cut = name.lastIndexOf(".");
    const parent = cut > 0 ? name.slice(0, cut) : name;
    groups.set(parent, (groups.get(parent) ?? 0) + 1);
  }
  const listed = [...groups]
    .sort((a, b) => cmpStr(a[0], b[0]))
    .map(([parent, n]) => `${parent} (${n})`)
    .join(", ");
  return `${label} ${count(modules.length, "module")}: ${listed}; ${tail}`;
}

/** One numbered requirement of a module's node: its number, its requirement, and the children shown beneath it. */
class Item {
  readonly req: KnowledgeObject | null;
  readonly number: string;
  readonly children: Item[] = [];

  constructor(req: KnowledgeObject | null, number: string) {
    this.req = req;
    this.number = number;
  }
}

/**
 * A module's node. Its requirements form a tree: a feature the module itself satisfies expanded into its sub-features
 * and stories, a goal reached by `refines` with its refined needs beneath it, and every requirement the module claims
 * or its rules rest on together with the lines above them; `items` are the numbered top-level requirements, those
 * rules resting on none last (as null).
 */
export class Node {
  readonly graph: Graph;
  readonly area: Module;
  readonly members: KnowledgeObject[];
  readonly scenarios: Scenario[];
  readonly actors: KnowledgeObject[];
  readonly rules: KnowledgeObject[];
  readonly counted: KnowledgeObject[];
  readonly own: Set<KnowledgeObject>;
  readonly rested: Map<KnowledgeObject, KnowledgeObject[]>;
  readonly loose: KnowledgeObject[];
  readonly shown: Set<KnowledgeObject>;
  readonly items: Item[];
  private _lines: string[] | null = null;
  private readonly _childrenText = new Map<string, string[]>();

  constructor(graph: Graph, area: Module) {
    this.graph = graph;
    this.area = area;
    const members = graph.objs.filter((o) => !(o instanceof Module) && graph.touching(o).includes(area));
    this.members = members;
    this.scenarios = members.filter((o): o is Scenario => o instanceof Scenario);
    this.actors = members.filter((o) => o instanceof Actor);
    this.rules = rulesOf(members);
    this.counted = countedOf(members);
    this.own = satisfied(graph, [area]);
    const rested = new Map<KnowledgeObject, KnowledgeObject[]>();
    const loose: KnowledgeObject[] = [];
    for (const rule of this.rules) {
      const found = reached(graph, rule);
      for (const req of found) rested.set(req, [...(rested.get(req) ?? []), rule]);
      if (!found.length) loose.push(rule);
    }
    this.rested = rested;
    this.loose = loose;
    this.shown = new Set([...this.own, ...rested.keys()]);
    this.items = this.build();
  }

  private build(): Item[] {
    const { graph } = this;
    const roots = [...new Set([...this.shown].map((req) => rootOf(graph, req)))].sort((a, b) =>
      cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!),
    );
    const items = roots.map((req, i) => this.item(req, String(i + 1)));
    if (this.loose.length) items.push(new Item(null, String(items.length + 1)));
    return items;
  }

  /** Whether the module claims `req` or a requirement beneath it. */
  private claims(req: KnowledgeObject): boolean {
    return this.own.has(req) || childrenOf(this.graph, req).some((child) => this.claims(child));
  }

  /** A requirement's line and the requirements shown beneath it. */
  private item(req: KnowledgeObject, number: string): Item {
    const item = new Item(req, number);
    const kids = childrenOf(this.graph, req);
    const expanded = req instanceof Feature && this.claims(req);
    kids.forEach((child, i) => {
      if (expanded || this.contains(child)) item.children.push(this.item(child, `${number}.${i + 1}`));
    });
    return item;
  }

  /** Whether the module claims `req` or a rule of this module rests on it or on a need beneath it. */
  private contains(req: KnowledgeObject): boolean {
    return this.claims(req) || this.rulesUnder(req).length > 0;
  }

  /** How many numbered requirements the node's tree holds. */
  numbered(): number {
    return this.items.filter((item) => item.req !== null).length;
  }

  /** Every number the node opens, a feature's children's included, in the order they are printed. */
  numbers(): string[] {
    const out: string[] = [];
    const walk = (items: readonly Item[]) => {
      for (const item of items) {
        out.push(item.number);
        walk(item.children);
      }
    };
    walk(this.items);
    return out;
  }

  /** Every distinct rule resting on `req` or on a requirement beneath it. */
  private rulesUnder(req: KnowledgeObject): KnowledgeObject[] {
    const rules = [...(this.rested.get(req) ?? [])];
    for (const child of childrenOf(this.graph, req)) rules.push(...this.rulesUnder(child));
    return [...new Set(rules)];
  }

  /** A numbered requirement's line: a feature's rule total and story count, a refined need's rule total and need
   * count, anything else's rules and criteria. */
  private itemLine(item: Item, depth = 0): string {
    const graph = this.graph;
    const req = item.req;
    const pad = "  ".repeat(depth);
    if (req === null) {
      return `${pad}${item.number}. Rules that reach no requirement (${this.loose.length})`;
    }
    if (req instanceof Feature) {
      return (
        `${pad}${item.number}. ${req.summary} ` +
        `(${count(this.rulesUnder(req).length, "rule")}, ` +
        `${count(storiesUnder(graph, req).length, "story", "stories")})`
      );
    }
    if (childrenOf(graph, req).length) {
      return (
        `${pad}${item.number}. ${text(req)} ` +
        `(${count(this.rulesUnder(req).length, "rule")}, ` +
        `${count(needsUnder(graph, req).length, "need")})`
      );
    }
    return (
      `${pad}${item.number}. ${text(req)} ` +
      `(${count((this.rested.get(req) ?? []).length, "rule")}, ` +
      `${count(criteriaOf(graph, req).length, "criterion", "criteria")})`
    );
  }

  private head(deps: Module[], uses: Module[], folded_: boolean): string[] {
    const { graph, area } = this;
    const cmd = runnerCommand();
    const out = [`## Area ${graph.nameOf.get(area)}: ${area.summary}`, ...area.binding()];
    const lists: Array<[string, Module[], string]> = [
      ["Depends on", deps, `\`${cmd} show <module>\` lists them`],
      ["Used by", uses, `\`${cmd} chain <module>\` lists them`],
    ];
    for (const [label, modules, tail] of lists) {
      if (!modules.length) continue;
      const named = `${label}: ${modules.map((m) => graph.nameOf.get(m)).join(", ")}`;
      const counts = folded(graph, label, modules, tail);
      out.push(folded_ && charLength(counts) < charLength(named) ? counts : named);
    }
    return out;
  }

  /** The node's lines; only while it would not fit, its dependency lists fold, then the deepest levels of its
   * requirement tree, each remaining line counting what lies beneath. */
  lines(): string[] {
    if (this._lines === null) {
      const deepest = Math.max(1, ...this.numbers().map((n) => n.split(".").length));
      const tries: Array<[boolean, number]> = [[false, deepest]];
      for (let d = deepest; d > 0; d--) tries.push([true, d]);
      for (const [folded, levels] of tries) {
        this._lines = this.body(folded, levels);
        if (fits(this._lines)) break;
      }
    }
    return this._lines!;
  }

  private body(folded: boolean, levels: number): string[] {
    const { graph, area } = this;
    const name = graph.nameOf.get(area)!;
    const cmd = runnerCommand();
    const uses = (graph.inn.get(area) ?? []).filter(
      (m): m is Module => m instanceof Module && m.depends_on.map((d) => resolve(d)).includes(area),
    );
    const deps = area.depends_on.map((d) => resolve(d) as Module);
    const out: string[] = [];
    const aboveEntries: Array<[Module, number, number]> = [];
    for (const whole of above(area)) {
      const other = nodeOf(graph, whole);
      if (other.rules.length || other.numbered()) aboveEntries.push([whole, other.rules.length, other.numbered()]);
    }
    if (aboveEntries.length) {
      out.push(
        "",
        `### Above (${aboveEntries.length}), open each with \`${cmd} area <name>\``,
      );
      for (const [whole, rules, reqs] of aboveEntries) {
        out.push(`- ${graph.nameOf.get(whole)} (${count(rules, "rule")}, ${count(reqs, "requirement")})`);
      }
    }
    out.push(...guideDirectory(area));
    for (const [cls, group] of byClass(this.actors)) {
      out.push("", `### ${cls} (${group.length})`);
      out.push(...group.map((o) => `- ${graph.nameOf.get(o)}: ${o.summary}`));
    }
    const numbered = this.numbered();
    out.push("", `### Requirements (${numbered}), open each with \`${cmd} area ${name} <n>\``);
    if (!this.items.length) out.push("No requirement is bound to this module.");
    const emit = (items: readonly Item[], depth: number) => {
      for (const item of items) {
        out.push(this.itemLine(item, depth));
        if (depth + 1 < levels) emit(item.children, depth + 1);
      }
    };
    emit(this.items, 0);
    for (const [cls, group] of byClass(this.counted)) {
      out.push("", `### ${cls} (${group.length}), open each with \`${cmd} area ${name} ${cls}\``);
    }
    const parts = graph.modules.filter((m) => resolve(m.parent) === area);
    if (parts.length) {
      out.push("", `### Parts (${parts.length}), open each with \`${cmd} area <name>\``);
      for (const part of parts) {
        const held = graph.objs.filter((o) => !(o instanceof Module) && graph.touching(o).includes(part));
        const debts = held.filter((o) => o instanceof Debt).length;
        out.push(
          `- ${graph.nameOf.get(part)}: ${part.summary} ` +
            `(${count(rulesOf(held).length, "rule")}, ${debts} debts)`,
        );
      }
    }
    return [...this.head(deps, uses, folded), ...out];
  }

  private find(number: string): Item {
    const walk = (items: readonly Item[]): Item | null => {
      for (const item of items) {
        if (item.number === number) return item;
        const found = walk(item.children);
        if (found !== null) return found;
      }
      return null;
    };
    const found = walk(this.items);
    if (found === null) {
      const opened = this.numbers().join(", ") || "none";
      fail(`no requirement ${number}: ${this.graph.nameOf.get(this.area)} opens ${opened}`);
    }
    return found;
  }

  /** Numbered requirement `number`: a feature with its children and its own rules, a story with its criteria, or the
   * rules that reach no requirement. `folded` prints its rules one line each instead of their full entries. */
  child(number: string, folded = false): string[] {
    const key = `${number}:${folded}`;
    if (!this._childrenText.has(key)) this._childrenText.set(key, this.childBody(number, folded));
    return this._childrenText.get(key)!;
  }

  private childBody(number: string, folded: boolean): string[] {
    const { graph, area } = this;
    const item = this.find(number);
    const req = item.req;
    if (req === null) return ruleLines(graph, this.loose, "## Rules that reach no requirement", folded);
    const rules = this.rested.get(req) ?? [];
    const out = [`## ${graph.nameOf.get(req)}: ${text(req)}`];
    const children = childrenOf(graph, req);
    if (req instanceof Feature) {
      out.push(...req.prose(), ...req.excludes.map((e) => `Excludes: ${e}`));
      out.push(
        "",
        `### Sub-features and stories (${children.length}), open each with ` +
          `\`${runnerCommand()} area ${graph.nameOf.get(area)} <n.m>\``,
      );
      children.forEach((child, i) => {
        out.push(this.itemLine(new Item(child, `${item.number}.${i + 1}`)));
      });
    } else if (children.length) {
      out.push(...req.prose());
      const excludes = (req as unknown as { excludes?: readonly string[] }).excludes ?? [];
      out.push(...excludes.map((e) => `Excludes: ${e}`));
      out.push(
        "",
        `### Needs (${children.length}), open each with ` +
          `\`${runnerCommand()} area ${graph.nameOf.get(area)} <n.m>\``,
      );
      children.forEach((child, i) => {
        out.push(this.itemLine(new Item(child, `${item.number}.${i + 1}`)));
      });
    } else {
      if (req instanceof Story) out.push(`So that: ${req.so_that}`);
      const criteria = criteriaOf(graph, req);
      out.push("", `### Criteria (${criteria.length})`);
      out.push(...criteria.map((c) => `- ${c.summary} (${c.tag()})`));
    }
    return [...out, "", ...ruleLines(graph, rules, "### Rules", folded)];
  }
}

export function nodeOf(graph: Graph, area: Module): Node {
  return scanned(`node:${graph.nameOf.get(area)}`, () => new Node(graph, area));
}

function classNamed(name: string): typeof KnowledgeObject {
  const cls = classes().find((c) => c.name === name);
  if (!cls) fail(`no class ${name}`);
  return cls;
}

export function systemCounts(graph: Graph): string[] {
  const members = graph.systemMembers();
  const cmd = runnerCommand();
  const names = [...new Set(members.map((o) => o.constructor.name))].sort(cmpStr);
  return [
    `## Area ${NAMELESS}, open each with \`${cmd} area system <Class>\``,
    ...names.map((n) => `- ${n} (${members.filter((o) => o.constructor.name === n).length})`),
  ];
}

/** (heading, entries, command) of the objects of a class in a module, or in the whole system when `area` is null. */
export function classSpec(graph: Graph, cls: typeof KnowledgeObject, area: Module | null = null): [string[], Entries, string] {
  const cmd = runnerCommand();
  if (area === null) {
    const objs = graph.systemMembers().filter((o) => o instanceof cls);
    return [[`## ${cls.name} in the whole system`], objs.map((o) => [graph.nameOf.get(o)!, o.summary] as const), `${cmd} area system ${cls.name}`];
  }
  const objs = graph.members(area).filter((o) => o instanceof cls);
  const name = graph.nameOf.get(area)!;
  return [[`## ${cls.name} in area ${name}`], objs.map((o) => [graph.nameOf.get(o)!, o.summary] as const), `${cmd} area ${name} ${cls.name}`];
}

/** Numbered requirement `number`, its rule entries folded to one line each when it would not fit the limit. */
export function childLines(node: Node, number: string): string[] {
  const lines = node.child(number);
  return fits(lines) ? lines : node.child(number, true);
}

export function moduleGuideLines(graph: Graph, area: Module, number: number | null = null): string[] {
  return composeModule(area, nodeOf(graph, area).scenarios, number);
}

/** What `area <module|system>` prints: the module node, its guide, one of its numbered requirements, or the objects of a class. */
export function areaLines(graph: Graph, name: string, arg: string | null = null, prefix = ""): string[] {
  if (name === "system") return arg === null ? systemCounts(graph) : treeNode(...classSpec(graph, classNamed(arg)), prefix)[0];
  const area = graph.find(name);
  if (!(area instanceof Module)) fail(`not a module: ${name}`);
  if (arg === null) return nodeOf(graph, area).lines();
  const [isGuide, secNum] = guideArg(arg, prefix);
  if (isGuide) return moduleGuideLines(graph, area, secNum);
  return NUMBER.test(arg) ? childLines(nodeOf(graph, area), arg) : treeNode(...classSpec(graph, classNamed(arg), area), prefix)[0];
}

/** The path's line and how it is used; `folded` keeps only the first and last file of a long chain. */
function whereHead(graph: Graph, path: string, part: Module, folded: boolean): string[] {
  const wholes = above(part).map((m) => graph.nameOf.get(m)!).join(" < ");
  const used = graph.usedBecause(path, folded);
  return [
    `${path} belongs to ${graph.nameOf.get(part)}` + (wholes ? `, part of ${wholes}` : ""),
    ...(used !== null ? [used] : []),
  ];
}

/**
 * One line per module of the file's chain: its counts and the command that opens its node, then where requirements are
 * read, because a file's edit bounds are its module and the rules that name it.
 */
function chainLines(graph: Graph, part: Module): string[] {
  const cmd = runnerCommand();
  const modules = [part, ...above(part)];
  const out = [`## Modules (${modules.length}), open each with \`${cmd} area <name>\``];
  for (const module of modules) {
    const node = nodeOf(graph, module);
    out.push(
      `- ${graph.nameOf.get(module)}: ${module.summary} ` +
        `(${count(node.rules.length, "rule")}, ${count(node.numbered(), "requirement")})`,
    );
  }
  out.push(`Requirements are read at design time with \`${cmd} requirements <topic>\` and \`${cmd} area <name>\`.`);
  return out;
}

/** The owning module, its node, the rules of it or of the wholes above whose strings name the file, and the header
 * lines. */
export function whereParts(graph: Graph, path: string, folded = false) {
  const part = graph.owner(path);
  if (part === null) fail(`no module owns ${path}`);
  const node = nodeOf(graph, part);
  const file = path.split("/").pop()!;
  const candidates = [...node.rules];
  for (const whole of above(part)) {
    for (const rule of nodeOf(graph, whole).rules) {
      if (!candidates.includes(rule)) candidates.push(rule);
    }
  }
  const matched = candidates.filter((r) => stringsOf(r).some((s) => s.includes(path) || s.includes(file)));
  return { node, matched, head: whereHead(graph, path, part, folded) };
}

/**
 * What `where <path>` prints: the path lines, one line per module of the chain with its counts, and the rules naming
 * the file; folding takes the rules to one line each, then the `used` chain, while it would not fit the limit.
 */
export function whereLines(graph: Graph, path: string, arg: string | null = null): string[] {
  const { node, matched, head } = whereParts(graph, path);
  if (arg !== null && NUMBER.test(arg)) return childLines(node, arg);
  if (arg !== null) return rulesLines(graph, path, matched, true, arg);
  const shortHead = whereHead(graph, path, graph.owner(path) as Module, true);
  const chain = chainLines(graph, node.area);
  const printed = (used: string[], foldRules: boolean): string[] => {
    const out = [...used, ...chain];
    if (matched.length) out.push("", ...rulesLines(graph, path, matched, foldRules));
    return out;
  };
  const steps: Array<[string[], boolean]> = [
    [head, false],
    [head, true],
    [shortHead, true],
  ];
  let out: string[] = [];
  for (const [used, foldRules] of steps) {
    out = printed(used, foldRules);
    if (fits(out)) return out;
  }
  return out;
}
