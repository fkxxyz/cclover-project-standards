/** Files and guidance: hand-written documents, rendered files, guides and their sections, and cited places. */

import { Element, runKind, itemProblems, unsayable } from "../core/element.ts";
import { field } from "../core/fields.ts";
import { globMatch, isDir, missingPath, normRel, pathExists, projectFiles, readText } from "../core/files.ts";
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
import { Debt, Decision, Evidence, type ReasonItem } from "./architecture.ts";
import { Placement, Rule, Standard } from "./governance.ts";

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
      return this._sharedReason(reasons);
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

  override cite(_whole: KnowledgeObject): string {
    return `\`${this.path}\``;
  }

  override runKind(): RunKind {
    return ROUTE;
  }

  override said(): Array<[string, unknown]> {
    return entries("when", many(this.when));
  }

  private _sharedReason(reasons: unknown[]): string[] {
    const decisions = reasons.filter((r): r is Decision => r instanceof Decision);
    if (!decisions.length) return [];
    const others = objects()
      .filter((o): o is Document => o instanceof Document && o !== this)
      .map((o) => many(o.because).map(resolve));
    const shared = decisions.filter((d) => others.some((rs) => rs.includes(d)));
    if (shared.length < decisions.length) return [];
    const names = currentGraph()?.nameOf ?? new Map<KnowledgeObject, string>();
    const labels = shared.map((d) => names.get(d) ?? "?").join(", ");
    return [
      `${this.path}: hand-written prose whose reason (${labels}) is shared with another document, so it excuses neither: give it a Decision only it rests on, or turn it into objects`,
    ];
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

function compose(whole: Guide | Page): string {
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
  for (const section of sectionsOf(whole)) {
    out.push(...section.lines(whole, 2));
  }
  return out.join("\n") + "\n";
}

export class Guide extends KnowledgeObject.with(
  {
    title: field<string>(),
    when: field<OneOrMany<string | Ref<KnowledgeObject>>>(),
    why: field<readonly (string | Ref<KnowledgeObject>)[]>([]),
  },
  { relations: { when: APPLIES_TO, why: RESTS_ON } },
) {
  static override question = "What must an agent do at one moment of a task, and why?";
  static override reasoned = "when";
  static override anywhere = true;

  markdown(): string {
    return compose(this);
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
    return saidProblems(this);
  }
}
registerClass(Guide);

export class Page extends Generated.with(
  {
    title: field<string>(),
    why: field<readonly (string | Ref<KnowledgeObject>)[]>([]),
    front: field<readonly (readonly [string, string])[]>([]),
  },
  { relations: { why: RESTS_ON } },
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

type SectionItem = string | Element | Ref<Guide | Document>;

export class Section extends KnowledgeObject.with(
  {
    of: field<Ref<Guide | Page | Section>>(),
    items: field<readonly SectionItem[]>([]),
  },
  { relations: { of: COMPOSITION, items: TRACE } },
) {
  static override question = "Which part of a guide is this, and what does it hold?";

  whole(): Guide | Page {
    const parent = resolve(this.of) as Guide | Page | Section;
    return parent instanceof Guide || parent instanceof Page ? parent : parent.whole();
  }

  lines(whole: Guide | Page, level: number): string[] {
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
      out.push(...sub.lines(whole, level + 1));
    }
    return out;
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
    .sort((a, b) => a._order - b._order);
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
  const graph = currentGraph();
  if (!graph) return guide.title;
  const full = graph.nameOf.get(guide) ?? guide.title;
  const dot = full.lastIndexOf(".");
  return dot === -1 ? full : full.slice(dot + 1);
}

function knownDocuments(): [Set<string>, string[]] {
  const exact = new Set<string>();
  const prefixes: string[] = [];
  for (const o of objects()) {
    if (o instanceof Generated) {
      exact.add(normRel(o.path));
    } else if (o instanceof Document) {
      const norm = normRel(o.path).replace(/\/+$/, "");
      exact.add(norm);
      if (norm) prefixes.push(norm + "/");
    } else if (o instanceof Evidence) {
      const mat = normRel(o.material);
      exact.add(mat);
      const base = pathMod.basename(mat);
      const dir = pathMod.dirname(mat);
      const home =
        base === "README.md"
          ? dir === "."
            ? ""
            : dir
          : mat.slice(0, mat.length - pathMod.extname(mat).length);
      prefixes.push((home ? home : ".") + "/");
    }
  }
  return [exact, prefixes];
}

/** The project files matching a glob that no Generated, Document or Evidence object names. */
export function unregistered(globs: readonly string[]): string[] {
  const [exact, prefixes] = knownDocuments();
  return projectFiles().filter(
    (p) => globs.some((g) => globMatch(p, g)) && !exact.has(p) && !prefixes.some((pre) => p.startsWith(pre)),
  );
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
