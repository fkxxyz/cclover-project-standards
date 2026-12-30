/** The statements an object is written in, each rendering its own run in a guide and showing itself. */

import { Element, citeAll, moreLines, reasonLabel } from "./element.ts";
import { field, type InferProps, type Options } from "./fields.ts";
import { isDir, isFile, pathExists, projectFiles, readSource } from "./files.ts";
import { KnowledgeObject, RESTS_ON, Relation, TRACE, say, type Names, type OneOrMany, type Ref } from "./model.ts";
import { escapeRegExp } from "./text.ts";

type SeeTarget = Ref<KnowledgeObject> | Element;

const pointFields = {
  claim: field<string>(),
  why: field<string | Ref<KnowledgeObject>>(""),
  more: field<readonly string[]>([]),
  see: field<OneOrMany<SeeTarget> | null>(null),
};

export interface Point extends InferProps<typeof pointFields> {}
export class Point extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc = "A claim a reader acts on, with the reason that lets them check it.";
  static override readonly relations: Record<string, Relation> = { why: RESTS_ON, see: TRACE };
  static override readonly ownSchema = pointFields;

  constructor(claim: string, options?: Options<typeof pointFields>) {
    super(claim, options);
  }

  override said(): Array<[string, unknown]> {
    return [["why", this.why]];
  }

  override shown(names: Names): string {
    if (!this.why) return this.claim;
    return `${this.claim} — ${reasonLabel(names, this.why)}`;
  }

  static renderRun(run: readonly unknown[], whole: KnowledgeObject): string[] {
    return (run as Point[]).flatMap((item) => [
      `- **${item.claim}**${item.why ? " " + say(item.why) : ""}${citeAll(item.see, whole)}`,
      ...moreLines(item.more, "  "),
    ]);
  }
}

const stepFields = {
  do: field<string>(),
  how: field<string | Ref<KnowledgeObject>>(""),
  more: field<readonly string[]>([]),
  see: field<OneOrMany<SeeTarget> | null>(null),
};

export interface Step extends InferProps<typeof stepFields> {}
export class Step extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc = "One action in an order that matters, with how to do it.";
  static override readonly relations: Record<string, Relation> = { how: RESTS_ON, see: TRACE };
  static override readonly ownSchema = stepFields;

  constructor(action: string, options?: Options<typeof stepFields>) {
    super(action, options);
  }

  override said(): Array<[string, unknown]> {
    return [["how", this.how]];
  }

  override shown(names: Names): string {
    if (!this.how) return this.do;
    return `${this.do} — ${reasonLabel(names, this.how)}`;
  }

  static renderRun(run: readonly unknown[], whole: KnowledgeObject): string[] {
    return (run as Step[]).flatMap((item, idx) => [
      `${idx + 1}. **${item.do}**${item.how ? " " + say(item.how) : ""}${citeAll(item.see, whole)}`,
      ...moreLines(item.more, "   "),
    ]);
  }
}

const caseFields = {
  when: field<string>(),
  do: field<string>(),
  see: field<OneOrMany<SeeTarget> | null>(null),
};

export interface Case extends InferProps<typeof caseFields> {}
export class Case extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc = "What to do in one situation: a row of a when-then table.";
  static override readonly relations: Record<string, Relation> = { see: TRACE };
  static override readonly ownSchema = caseFields;

  constructor(when: string, action: string, options?: Options<typeof caseFields>) {
    super(when, action, options);
  }

  override shown(_names: Names): string {
    return `when ${this.when}: ${this.do}`;
  }

  static renderRun(run: readonly unknown[], whole: KnowledgeObject): string[] {
    return ["| When | Do |", "| --- | --- |", ...(run as Case[]).map((c) => `| ${c.when} | ${c.do}${citeAll(c.see, whole)} |`)];
  }
}

const questionFields = {
  ask: field<string>(),
  more: field<readonly string[]>([]),
  see: field<OneOrMany<SeeTarget> | null>(null),
};

export interface Question extends InferProps<typeof questionFields> {}
export class Question extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc = "A question the reader answers about their own work.";
  static override readonly relations: Record<string, Relation> = { see: TRACE };
  static override readonly ownSchema = questionFields;

  constructor(ask: string, options?: Options<typeof questionFields>) {
    super(ask, options);
  }

  override shown(_names: Names): string {
    return this.ask;
  }

  static renderRun(run: readonly unknown[], whole: KnowledgeObject): string[] {
    return (run as Question[]).flatMap((item) => [
      `- ${item.ask}${citeAll(item.see, whole)}`,
      ...moreLines(item.more, "  "),
    ]);
  }
}

const rejectedFields = {
  option: field<string>(),
  why: field<string>(),
  see: field<OneOrMany<SeeTarget> | null>(null),
};

export interface Rejected extends InferProps<typeof rejectedFields> {}
export class Rejected extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc = "An option weighed and not taken, with why: a row of a rejected-options table.";
  static override readonly relations: Record<string, Relation> = { see: TRACE };
  static override readonly ownSchema = rejectedFields;

  constructor(option: string, why: string, options?: Options<typeof rejectedFields>) {
    super(option, why, options);
  }

  override shown(_names: Names): string {
    return `${this.option} (${this.why})`;
  }

  static renderRun(run: readonly unknown[], whole: KnowledgeObject): string[] {
    return [
      "| Rejected | Why not |",
      "| --- | --- |",
      ...(run as Rejected[]).map((r) => `| ${r.option} | ${r.why}${citeAll(r.see, whole)} |`),
    ];
  }
}

const measureFields = {
  what: field<string>(),
  value: field<unknown>(),
  unit: field<string>(""),
  method: field<string>(""),
  see: field<OneOrMany<SeeTarget> | null>(null),
};

export interface Measure extends InferProps<typeof measureFields> {}
export class Measure extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc =
    "One measured value, with its unit and how it was measured: a row of a measurements table.";
  static override readonly relations: Record<string, Relation> = { see: TRACE };
  static override readonly ownSchema = measureFields;

  constructor(what: string, value: unknown, options?: Options<typeof measureFields>) {
    super(what, value, options);
  }

  override shown(_names: Names): string {
    const unit = this.unit ? ` ${this.unit}` : "";
    const method = this.method ? ` (${this.method})` : "";
    return `${this.what}: ${this.value}${unit}${method}`;
  }

  static renderRun(run: readonly unknown[], whole: KnowledgeObject): string[] {
    return [
      "| Measured | Value | How |",
      "| --- | --- | --- |",
      ...(run as Measure[]).map(
        (m) => `| ${m.what} | ${String(m.value)}${m.unit ? " " + m.unit : ""} | ${m.method}${citeAll(m.see, whole)} |`,
      ),
    ];
  }
}

const principleFields = {
  claim: field<string>(),
  because: field<readonly (string | Ref<KnowledgeObject>)[]>([]),
  so: field<readonly string[]>([]),
  see: field<OneOrMany<SeeTarget> | null>(null),
};

export interface Principle extends InferProps<typeof principleFields> {}
export class Principle extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc =
    "A claim argued, not listed: `because` is the chain of premises that makes it hold, each following from the ones before, and `so` is what follows from it for the reader's action.";
  static override readonly relations: Record<string, Relation> = { because: RESTS_ON, see: TRACE };
  static override readonly ownSchema = principleFields;

  constructor(claim: string, options?: Options<typeof principleFields>) {
    super(claim, options);
  }

  override said(): Array<[string, unknown]> {
    return this.because.map((b, i): [string, unknown] => [`because[${i}]`, b]);
  }

  override shown(_names: Names): string {
    return this.claim;
  }

  static renderRun(run: readonly unknown[], whole: KnowledgeObject): string[] {
    const out: string[] = [];
    (run as Principle[]).forEach((p, idx) => {
      if (idx > 0) out.push("");
      out.push(`**${p.claim}**${citeAll(p.see, whole)}`);
      const premises = p.because.map(say);
      if (premises.length) {
        out.push("", "Because:", ...premises.map((b, i) => `${i + 1}. ${b}`));
      }
      if (p.so.length) {
        out.push("", "So:", ...p.so.map((c) => `- ${c}`));
      }
    });
    return out;
  }
}

const codeFields = {
  language: field<string>(),
  lines: field<readonly string[]>(),
};

export interface Code extends InferProps<typeof codeFields> {}
export class Code extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc =
    "A block of code in its own language, written as the reader would write it: each element is one fenced block.";
  static override readonly ownSchema = codeFields;

  constructor(language: string, lines: readonly string[]) {
    super(language, lines);
  }

  override shown(_names: Names): string {
    const lines = typeof this.lines === "string" ? [this.lines] : [...this.lines];
    return `[${this.language}] ${lines.length} lines`;
  }

  static renderRun(run: readonly unknown[], _whole: KnowledgeObject): string[] {
    const out: string[] = [];
    (run as Code[]).forEach((code, idx) => {
      if (idx > 0) out.push("");
      out.push(`\`\`\`${code.language}`, ...code.lines, "```");
    });
    return out;
  }
}

const sourceFields = {
  path: field<string>(),
  role: field<string>(""),
  symbol: field<string>(""),
  see: field<OneOrMany<SeeTarget> | null>(null),
};

export interface Source extends InferProps<typeof sourceFields> {}
export class Source extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc =
    "A verified reference to a project file (optionally naming a symbol inside it) or a non-empty directory.";
  static override readonly relations: Record<string, Relation> = { see: TRACE };
  static override readonly ownSchema = sourceFields;

  constructor(path: string, options?: Options<typeof sourceFields>) {
    super(path, options);
  }

  normPath(): string {
    return this.path.trim().replace(/^\.\//, "").replace(/\/+$/, "");
  }

  label(): string {
    return this.symbol ? `\`${this.path}\` (\`${this.symbol}\`)` : `\`${this.path}\``;
  }

  cite(_whole: KnowledgeObject): string {
    return this.label();
  }

  override shown(_names: Names): string {
    const head = this.symbol ? `${this.path} (${this.symbol})` : this.path;
    return this.role ? `${head}: ${this.role}` : head;
  }

  override problems(fieldName: string, inline = false): string[] {
    const norm = this.normPath();
    if (!norm) return [`${fieldName}: path must not be empty`];
    if (norm.startsWith("/") || /^[A-Za-z]:[\\/]/.test(norm) || norm.split("/").includes("..")) {
      return [`${fieldName}: path escapes project root: ${this.path}`];
    }
    if (!pathExists(norm)) {
      return [`${fieldName}: path does not exist: ${this.path}`];
    }
    const found: string[] = [];
    if (!inline && !this.role.trim()) {
      found.push(`${fieldName}: Source in a section needs \`role\` saying what it holds`);
    }
    if (isDir(norm)) {
      if (!projectFiles().some((p) => p.startsWith(norm + "/"))) {
        found.push(`${fieldName}: directory has no tracked files: ${this.path}`);
      }
      if (this.symbol.trim()) {
        found.push(`${fieldName}: symbol \`${this.symbol}\` cannot be checked on directory \`${this.path}\``);
      }
    } else if (isFile(norm) && this.symbol.trim()) {
      const text = readSource(norm);
      const rx = new RegExp(`(?<![\\w$])${escapeRegExp(this.symbol)}(?![\\w$])`);
      if (!rx.test(text)) {
        found.push(`${fieldName}: \`${this.symbol}\` is not found in \`${this.path}\``);
      }
    }
    return found;
  }

  static renderRun(run: readonly unknown[], whole: KnowledgeObject): string[] {
    return [
      "| Code | Role |",
      "| --- | --- |",
      ...(run as Source[]).map((s) => `| ${s.label()} | ${s.role}${citeAll(s.see, whole)} |`),
    ];
  }
}
