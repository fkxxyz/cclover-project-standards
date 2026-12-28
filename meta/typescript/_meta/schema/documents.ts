/** Files and guidance: hand-written documents, rendered files, guides and their sections, and cited places. */

import { Element, runKind, itemProblems, unsayable } from "../core/element.ts";
import { field } from "../core/fields.ts";
import { isDir, missingPath, normRel, pathExists, readText } from "../core/files.ts";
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
import { fs, pathMod } from "../core/node.ts";
import { ROOT, currentGraph, runnerCommand } from "../core/runtime.ts";
import { escapeRegExp } from "../core/text.ts";
import { Debt, Decision, type Command, type ReasonItem } from "./architecture.ts";
import { Placement, Rule, Standard } from "./governance.ts";
import { Agent, Situation, User } from "./requirements.ts";

/** The one sentence every project's AGENTS.md carries beside the briefing command. */
export const BRIEFING_RULE =
  "Never cut its output, or a subcommand's, with `head`, `tail`, `grep`, `sed`, `awk`, `cut`, `less` or any partial read: " +
  "a cut leaves no mark, and work from an incomplete map is where a project's loss of control starts.";

function countMarkdownFiles(absDir: string): number {
  let total = 0;
  for (const entry of fs.readdirSync(absDir, { withFileTypes: true })) {
    const full = pathMod.join(absDir, entry.name);
    if (entry.isDirectory()) {
      total += countMarkdownFiles(full);
    } else if (entry.isFile() && entry.name.endsWith(".md")) {
      total++;
    }
  }
  return total;
}

export class Document extends CodeObject.with(
  {
    path: field<string>(),
    when: field<OneOrMany<string | Ref<KnowledgeObject>>>(),
    because: field<OneOrMany<ReasonItem>>([]),
    unmigrated: field<readonly number[]>([]),
  },
  { relations: { when: APPLIES_TO, because: RESTS_ON } },
) {
  static override question = "What prose lives in a file, and when should it be read?";
  static override anywhere = true;

  override check(): string[] {
    const found = missingPath(this.path);
    const reasons = many(this.because).map(resolve);
    if (!reasons.some((r) => r instanceof Decision || r instanceof Debt)) {
      found.push(`${this.path}: requires a Decision or Debt in \`because\` explaining why it stays hand-written prose`);
    } else if (this.unmigrated.length > 0 && !reasons.some((r) => r instanceof Debt)) {
      found.push(`${this.path}: unmigrated Document must reference a Debt in \`because\``);
    }
    return found;
  }

  override warn(): string[] {
    const reasons = many(this.because).map(resolve);
    const isDebt = reasons.some((r) => r instanceof Debt);
    if (!this.unmigrated.length && !isDebt) {
      return []; // whether its reason is its own takes the other documents: see checks/reasons
    }
    if (!pathExists(this.path)) return [];
    const files = isDir(this.path) ? countMarkdownFiles(pathMod.join(ROOT, this.path)) : 1;
    if (this.unmigrated.length) {
      const chapters = this.unmigrated.join(", ");
      return [
        `${files} file${files !== 1 ? "s" : ""} still ${files !== 1 ? "hold" : "holds"} the prose of arc42 chapter ${chapters}, to become objects`,
      ];
    }
    return [`${files} Debt-backed document${files !== 1 ? "s" : ""} at ${this.path}, to become objects or retire`];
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
    of: field<Ref<Guide | Page | Section>>(),
    items: field<readonly SectionItem[]>([]),
    opens: field<string>(""), // the condition under which a reader opens it, as a phrase; a guide shows it as one line until then
  },
  { relations: { of: COMPOSITION, items: TRACE } },
) {
  static override question = "Which part of a guide is this, and what does it hold?";

  override said(): Array<[string, unknown]> {
    return this.opens ? [["opens", this.opens]] : [];
  }

  whole(): Guide | Page {
    const parent = resolve(this.of) as Guide | Page | Section;
    return parent instanceof Guide || parent instanceof Page ? parent : parent.whole();
  }

  lines(whole: Guide | Page, level: number, numbers: Map<Section, number> | null = null): string[] {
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
      if (numbers !== null && sub.opens) out.push("", sub.opening(whole as Guide, numbers));
      else out.push(...sub.lines(whole, level + 1, numbers));
    }
    return out;
  }

  /** The one line a reader meets for a section it opens on a condition. */
  opening(whole: Guide, numbers: Map<Section, number>): string {
    return `- ${this.summary}: open when ${this.opens}; \`guide ${guideName(whole)}.${numbers.get(this)}\``;
  }

  override check(): string[] {
    return this.items.flatMap((item, i) => itemProblems(`items[${i}]`, item));
  }

  override cite(whole: KnowledgeObject): string {
    const home = this.whole();
    return home === whole ? `"${this.summary}"` : `${home.cite(whole)}, "${this.summary}"`;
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

function sectionsOf(whole: Guide | Page | Section): Section[] {
  return objects()
    .filter((o): o is Section => o instanceof Section && resolve(o.of) === whole)
    .sort((a, b) => a.creationOrder() - b.creationOrder());
}

/** Each section of a guide, every level, numbered in the order a reader walks them: `guide <name>.<n>` opens it. */
export function sectionNumbers(whole: Guide | Page | Section): Map<Section, number> {
  const order: Section[] = [];
  const walk = (parent: Guide | Page | Section): void => {
    for (const section of sectionsOf(parent)) {
      order.push(section);
      walk(section);
    }
  };
  walk(whole);
  return new Map(order.map((section, i) => [section, i + 1]));
}

function numberedSections(whole: Guide | Page): Section[] {
  return [...sectionNumbers(whole)].sort((a, b) => a[1] - b[1]).map(([section]) => section);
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
export function unprintable(whole: Guide | Page | Section | Generated): string[] {
  const found = saidProblems(whole);
  for (const section of sectionsOf(whole as Guide | Page | Section)) {
    found.push(...Section.prototype.check.call(section), ...unprintable(section));
  }
  return found;
}
