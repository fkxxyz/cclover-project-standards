/** Files and guidance: hand-written documents, rendered files, guides and their sections, and cited places. */

import { Element, runKind, itemProblems, itemValueProblems, unsayable } from "../core/element.ts";
import { Source } from "../core/elements.ts";
import { field } from "../core/fields.ts";
import { isDir, isFile, missingPath, normRel, pathExists, projectFiles, readText } from "../core/files.ts";
import {
  APPLIES_TO,
  COMPOSITION,
  CodeObject,
  KnowledgeObject,
  RESTS_ON,
  TRACE,
  many,
  objects,
  registerClass,
  resolve,
  say,
  type OneOrMany,
  type Ref,
  type RunKind,
} from "../core/model.ts";
import { fail } from "../core/node.ts";
import { currentGraph, runnerCommand } from "../core/runtime.ts";
import { escapeRegExp } from "../core/text.ts";
import { Decision, Module, type Command, type ReasonItem, type Scenario } from "./architecture.ts";
import { Placement, Rule, Standard } from "./governance.ts";
import { Agent, Situation, User } from "./requirements.ts";

/** The one sentence every project's AGENTS.md carries beside the briefing command. */
export const BRIEFING_RULE =
  "Never cut its output, or a subcommand's, with `head`, `tail`, `grep`, `sed`, `awk`, `cut`, `less` or any partial read: " +
  "a cut leaves no mark, and work from an incomplete map is where a project's loss of control starts.";

export class Document extends CodeObject.with(
  {
    path: field<string>(),
    when: field<OneOrMany<string | Ref<KnowledgeObject>>>(),
    because: field<OneOrMany<ReasonItem>>([]),
  },
  { relations: { when: APPLIES_TO, because: RESTS_ON } },
) {
  static override question = "What prose lives in a file, and when should it be read?";
  static override anywhere = true;

  override check(): string[] {
    const found = missingPath(this.path);
    const reasons = many(this.because).map(resolve);
    if (!reasons.some((r) => r instanceof Decision)) {
      found.push(`${this.path}: requires a Decision in \`because\` explaining why it stays hand-written prose`);
    }
    return found;
  }

  override coveredPaths(): string[] {
    const norm = normRel(this.path).replace(/\/+$/, "");
    return norm ? [norm, norm + "/"] : [norm];
  }

  override cite(_whole: KnowledgeObject): string {
    return `\`${this.path}\``;
  }

  override runKind(): RunKind {
    return ROUTE;
  }

  override said(): Array<[string, unknown]> {
    return entries("when", many(this.when));
  }

}
registerClass(Document);

export abstract class Generated extends CodeObject.with(
  {
    path: field<string>(),
    when: field<OneOrMany<string | Ref<KnowledgeObject>>>(),
  },
  { relations: { when: APPLIES_TO } },
) {
  static override question = "Which tracked file is rendered from objects?";
  static override reasoned = "when";
  static override anywhere = true;

  static override abstractMethods: readonly string[] = ["render"];

  abstract render(): string;

  override coveredPaths(): string[] {
    return [normRel(this.path)];
  }

  override cite(_whole: KnowledgeObject): string {
    return `\`${this.path}\``;
  }

  override check(): string[] {
    const cmd = runnerCommand();
    if (!pathExists(this.path)) {
      return [`${this.path} is missing: run \`${cmd} render\``];
    }
    if (readText(this.path) !== this.render()) {
      return [`${this.path} differs from its objects: edit the objects, then run \`${cmd} render\``];
    }
    return [];
  }
}
registerClass(Generated);

/**
 * A guide's or a page's Markdown: its title, its summary and why, then its sections in the order they were created. A
 * guide's section whose `opens` names a condition is one line, opened by `guide <name> <n>`; `number` prints that section
 * alone, its own sub-sections folded the same way.
 */
function compose(whole: Guide | Page, number: number | null = null): string {
  if (number !== null) {
    const section = numberedSections(whole)[number - 1]!;
    return [`# ${whole.title}`, ...section.lines(whole, 2, sectionNumbers(whole))].join("\n") + "\n";
  }
  const frontPairs = whole instanceof Page ? whole.front : [];
  const frontLines = frontPairs.map(([k, v]) => `${k}: ${v}`);
  const out: string[] = [
    ...(frontLines.length ? ["---", ...frontLines, "---", ""] : []),
    `# ${whole.title}`,
    "",
  ];
  if (whole instanceof Guide) {
    out.push(`Read when: ${many(whole.when).map(say).join(" ")}`, "");
  }
  out.push([whole.summary, ...whole.why].map(say).join(" "));
  const numbers = whole instanceof Guide ? sectionNumbers(whole) : null;
  for (const section of sectionsOf(whole)) {
    if (numbers !== null && section.opens) out.push("", section.opening(whole as Guide, numbers));
    else out.push(...section.lines(whole, 2, numbers));
  }
  return out.join("\n") + "\n";
}

export class Guide extends KnowledgeObject.with(
  {
    title: field<string>(),
    when: field<OneOrMany<string | Ref<KnowledgeObject>>>(),
    why: field<readonly (string | Ref<KnowledgeObject>)[]>([]),
    serves: field<readonly Ref<KnowledgeObject>[]>([]),
  },
  { relations: { when: APPLIES_TO, why: RESTS_ON, serves: RESTS_ON } },
) {
  static override question = "What must an agent do at one moment of a task, and why?";
  static override reasoned = "serves";
  static override grounded = true;
  static override anywhere = true;

  markdown(number: number | null = null): string {
    return compose(this, number);
  }

  override cite(_whole: KnowledgeObject): string {
    return `\`guide ${guideName(this)}\``;
  }

  override runKind(): RunKind {
    return ROUTE;
  }

  override said(): Array<[string, unknown]> {
    return [...entries("when", many(this.when)), ...entries("why", this.why)];
  }

  override check(): string[] {
    const found = saidProblems(this);
    const named = many(this.when).map(resolve);
    if (!named.some((w) => w instanceof Situation || w instanceof User || w instanceof Agent)) {
      found.push("`when` names no situation, user or agent");
    }
    return found;
  }
}
registerClass(Guide);

export class Page extends Generated.with(
  {
    title: field<string>(),
    why: field<readonly (string | Ref<KnowledgeObject>)[]>([]),
    front: field<readonly (readonly [string, string])[]>([]),
    serves: field<readonly Ref<KnowledgeObject>[]>([]), // what an agent given this file is taken through, never printed
  },
  { relations: { why: RESTS_ON, serves: RESTS_ON } },
) {
  static override question = "Which file does a framework load or a person read, and what does it say?";

  override said(): Array<[string, unknown]> {
    return entries("why", this.why);
  }

  override check(): string[] {
    // A page that cannot be composed has nothing to compare its file with.
    return unprintable(this).length ? saidProblems(this) : super.check();
  }

  override render(): string {
    return compose(this);
  }
}
registerClass(Page);

type SectionItem = string | Element | Ref<Command | Guide | Document>;

export class Section extends KnowledgeObject.with(
  {
    of: field<Ref<Guide | Page | Module | Section>>(),
    items: field<readonly SectionItem[]>([]),
    opens: field<string>(""), // the condition under which a reader opens it, as a phrase; a guide shows it as one line until then
  },
  { relations: { of: COMPOSITION, items: TRACE } },
) {
  static override question = "Which part of a guide is this, and what does it hold?";

  override said(): Array<[string, unknown]> {
    return this.opens ? [["opens", this.opens]] : [];
  }

  whole(): Guide | Page | Module {
    const parent = resolve(this.of) as Guide | Page | Module | Section;
    return parent instanceof Guide || parent instanceof Page || parent instanceof Module ? parent : parent.whole();
  }

  lines(whole: Guide | Page | Module, level: number, numbers: Map<Section, number> | null = null): string[] {
    const [problem] = this.items.flatMap((item, i) => itemProblems(`items[${i}]`, item));
    if (problem) throw new TypeError(`${currentGraph().nameOf.get(this)}: ${problem}`);
    const out: string[] = ["", `${"#".repeat(level)} ${this.summary}`];
    const items = this.items.map(resolve);
    let i = 0;
    while (i < items.length) {
      const kind = runKind(items[i]);
      const start = i++;
      while (i < items.length && runKind(items[i]) === kind) i++;
      out.push("", ...kind.renderRun!(items.slice(start, i), whole));
    }
    for (const sub of sectionsOf(this)) {
      if (numbers !== null && sub.opens) out.push("", sub.opening(whole as Guide | Module, numbers));
      else out.push(...sub.lines(whole, level + 1, numbers));
    }
    return out;
  }

  /** The one line a reader meets for a section it opens on a condition. */
  opening(whole: Guide | Module, numbers: Map<Section, number>): string {
    if (whole instanceof Module) {
      return `- ${this.summary}: open when ${this.opens}; \`${runnerCommand()} area ${currentGraph().nameOf.get(whole)} guide.${numbers.get(this)}\``;
    }
    return `- ${this.summary}: open when ${this.opens}; \`guide ${guideName(whole)}.${numbers.get(this)}\``;
  }

  renderProblems(): string[] {
    return this.items.flatMap((item, i) => itemProblems(`items[${i}]`, item));
  }

  override check(): string[] {
    const found = this.renderProblems();
    for (let i = 0; i < this.items.length; i++) {
      found.push(...itemValueProblems(`items[${i}]`, this.items[i]));
    }
    const home = this.whole();
    if (home instanceof Module) {
      const graph = currentGraph();
      const inside = graph.within(home);
      for (const [fieldName, src] of sectionSources(this)) {
        const norm = src.normPath();
        if (!norm || !pathExists(norm)) continue;
        if (isFile(norm)) {
          const owner = graph.owner(norm);
          if (owner === null || !inside.has(owner)) {
            found.push(`${fieldName}: \`${src.path}\` does not belong to ${graph.nameOf.get(home)}`);
          }
        } else if (isDir(norm)) {
          const dirFiles = projectFiles().filter((p) => p.startsWith(norm + "/"));
          if (dirFiles.length && !dirFiles.every((p) => {
            const owner = graph.owner(p);
            return owner !== null && inside.has(owner);
          })) {
            found.push(`${fieldName}: \`${src.path}\` does not belong to ${graph.nameOf.get(home)}`);
          }
        }
      }
    }
    return found;
  }

  override cite(whole: KnowledgeObject): string {
    const home = this.whole();
    if (home === whole) return `"${this.summary}"`;
    if (home instanceof Module) return `\`area ${currentGraph().nameOf.get(home)} guide\`, "${this.summary}"`;
    return `${home.cite(whole)}, "${this.summary}"`;
  }
}
registerClass(Section);

export class Anchor extends CodeObject.with({
  file: field<string>(),
}) {
  static override question = "Which place in a hand-written file is cited?";
  static override collect = true;
  static override anywhere = true;

  override cite(_whole: KnowledgeObject): string {
    return `\`${this.file}\`, "${this.summary}"`;
  }

  override check(): string[] {
    if (!pathExists(this.file)) {
      return [`path does not exist: ${this.file}`];
    }
    const start = new RegExp(`^(#+ |\\*\\*)(\\d+\\. )?${escapeRegExp(this.summary)}`, "m");
    return start.test(readText(this.file)) ? [] : [`${this.file} has no heading "${this.summary}"`];
  }
}
registerClass(Anchor);

export function sectionsOf(whole: Guide | Page | Module | Section): Section[] {
  return objects()
    .filter((o): o is Section => o instanceof Section && resolve(o.of) === whole)
    .sort((a, b) => a.creationOrder() - b.creationOrder());
}

/** Each section of a guide, every level, numbered in the order a reader walks them: `guide <name>.<n>` opens it. */
export function sectionNumbers(whole: Guide | Page | Module | Section): Map<Section, number> {
  const order: Section[] = [];
  const walk = (parent: Guide | Page | Module | Section): void => {
    for (const section of sectionsOf(parent)) {
      order.push(section);
      walk(section);
    }
  };
  walk(whole);
  return new Map(order.map((section, i) => [section, i + 1]));
}

export function numberedSections(whole: Guide | Page | Module): Section[] {
  return [...sectionNumbers(whole)].sort((a, b) => a[1] - b[1]).map(([section]) => section);
}

/** Every (field, Source) placed directly in `section.items` or cited in an item's `see`. */
export function sectionSources(section: Section): Array<[string, Source]> {
  const found: Array<[string, Source]> = [];
  for (let i = 0; i < section.items.length; i++) {
    const item = resolve(section.items[i]);
    if (item instanceof Source) found.push([`items[${i}]`, item]);
    let targets: unknown[] = [];
    try {
      const see = resolve((item as { see?: unknown }).see);
      targets = see === null || see === undefined ? [] : many(see).map((t) => resolve(t));
    } catch {
      // handled by graph checks
    }
    for (const target of targets) {
      if (target instanceof Source) found.push([`items[${i}].see`, target]);
    }
  }
  return found;
}

/** Every `Source` inside the sections beneath `whole`, recursively. */
export function moduleSources(whole: Module | Section): Source[] {
  const found: Source[] = [];
  for (const section of sectionsOf(whole)) {
    found.push(...sectionSources(section).map(([, src]) => src));
    found.push(...moduleSources(section));
  }
  return found;
}

/** Compact guide heading and section lines for a module's first-screen view. */
export function guideDirectory(area: Module): string[] {
  const sections = sectionsOf(area);
  if (!sections.length) return [];
  const name = currentGraph().nameOf.get(area)!;
  const cmd = runnerCommand();
  const numbers = sectionNumbers(area);
  const noun = sections.length === 1 ? "section" : "sections";
  return [
    "",
    `### Guide (${sections.length} ${noun}), open with \`${cmd} area ${name} guide\``,
    ...sections.map((s) => (s.opens ? s.opening(area, numbers) : `- ${s.summary}`)),
  ];
}

/** [isGuideQuery, optionalSectionNumber] from `area <module> [arg] [prefix]`. */
export function guideArg(arg: string | null, prefix: string): [boolean, number | null] {
  if (arg === "guide") {
    if (!prefix) return [true, null];
    if (!/^\d+$/.test(prefix)) fail(`invalid section number: ${prefix}`);
    return [true, Number(prefix)];
  }
  if (arg !== null && arg.startsWith("guide.")) {
    const tail = arg.slice("guide.".length);
    if (!/^\d+$/.test(tail)) fail(`invalid section number: ${tail}`);
    return [true, Number(tail)];
  }
  return [false, null];
}

/** What `area <module> guide[.<n>]` prints: the module's guide sections and any scenarios involving it. */
export function composeModule(area: Module, scenarios: readonly Scenario[], number: number | null = null): string[] {
  const graph = currentGraph();
  const name = graph.nameOf.get(area)!;
  const sections = sectionsOf(area);
  if (!sections.length) fail(`no guide for ${name}`);
  const numbers = sectionNumbers(area);
  if (number !== null) {
    const ordered = numberedSections(area);
    if (number < 1 || number > ordered.length) {
      fail(`no section ${number} in ${name} guide: it has ${ordered.length}`);
    }
    return [`# Guide: ${name}`, ...ordered[number - 1]!.lines(area, 2, numbers)];
  }
  const out = [`# Guide: ${name}`, "", [area.summary, ...area.prose()].join(" ")];
  for (const section of sections) {
    if (section.opens) out.push("", section.opening(area, numbers));
    else out.push(...section.lines(area, 2, numbers));
  }
  if (scenarios.length) {
    const cmd = runnerCommand();
    out.push(
      "",
      `## Scenarios (${scenarios.length}), open each with \`${cmd} show <name>\``,
      ...scenarios.map((s) => `- ${graph.nameOf.get(s)}: ${s.summary}`),
    );
  }
  return out;
}

/** The kind of a guide or a document placed among a section's items: a run of them is a table of what to read when. */
const ROUTE: RunKind = {
  renderRun(run, whole) {
    const rows = new Map<unknown, string[]>(); // one row per situation, in the order the run first reaches it
    for (const r of run as Array<Guide | Document>) {
      for (const rawW of many(r.when)) {
        const w = resolve(rawW);
        const list = rows.get(w) ?? [];
        list.push(r.cite(whole));
        rows.set(w, list);
      }
    }
    return [
      "| When | Read |",
      "| --- | --- |",
      ...[...rows.entries()].map(([w, reads]) => `| ${say(w)} | ${reads.join(", ")} |`),
    ];
  },
};

/** The name a guide is asked for and cited by. */
export function guideName(guide: Guide): string {
  const full = currentGraph().nameOf.get(guide)!;
  return full.slice(full.lastIndexOf(".") + 1);
}

const GOVERNANCE_CLASSES = [Standard, Placement, Rule, Generated, Document] as const;

export function isGovernanceObject(obj: KnowledgeObject): boolean {
  return GOVERNANCE_CLASSES.some((cls) => obj instanceof cls);
}

function entries(field: string, values: readonly unknown[]): Array<[string, unknown]> {
  return values.map((v, i) => [`${field}[${i}]`, v]);
}

function saidProblems(obj: KnowledgeObject): string[] {
  return obj.said().flatMap(([name, value]) => unsayable(name, value));
}

/** Why a guide or a rendered file cannot be composed: its own problems and those of every section in it. */
export function unprintable(whole: Guide | Page | Module | Section | Generated): string[] {
  const found = saidProblems(whole);
  for (const section of sectionsOf(whole as Guide | Page | Module | Section)) {
    found.push(...section.renderProblems(), ...unprintable(section));
  }
  return found;
}
