/** The statements an object is written in, each rendering its own run in a guide and showing itself. */

import { Element, citeAll, moreLines, reasonLabel } from "./element.ts";
import { field, type SchemaRecord } from "./fields.ts";
import { KnowledgeObject, RESTS_ON, Relation, TRACE, say, type Names, type OneOrMany, type Ref } from "./model.ts";

interface PointOptions {
  why?: string | Ref<KnowledgeObject>;
  more?: readonly string[];
  see?: OneOrMany<Ref<KnowledgeObject>> | null;
}

export class Point extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc = "A claim a reader acts on, with the reason that lets them check it.";
  static override readonly relations: Record<string, Relation> = { why: RESTS_ON, see: TRACE };
  static override readonly ownSchema: SchemaRecord = {
    claim: field<string>(),
    why: field<string | Ref<KnowledgeObject>>(""),
    more: field<readonly string[]>([]),
    see: field<OneOrMany<Ref<KnowledgeObject>> | null>(null),
  };

  readonly claim: string;
  readonly why: string | Ref<KnowledgeObject>;
  readonly more: readonly string[];
  readonly see: OneOrMany<Ref<KnowledgeObject>> | null;

  constructor(claimOrInit: string | ({ claim: string } & PointOptions), opts?: PointOptions) {
    super();
    if (typeof claimOrInit === "string") {
      this.claim = claimOrInit;
      this.why = opts?.why ?? "";
      this.more = opts?.more ?? [];
      this.see = opts?.see ?? null;
    } else {
      this.claim = claimOrInit.claim;
      this.why = claimOrInit.why ?? "";
      this.more = claimOrInit.more ?? [];
      this.see = claimOrInit.see ?? null;
    }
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

interface StepOptions {
  how?: string | Ref<KnowledgeObject>;
  more?: readonly string[];
  see?: OneOrMany<Ref<KnowledgeObject>> | null;
}

export class Step extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc = "One action in an order that matters, with how to do it.";
  static override readonly relations: Record<string, Relation> = { how: RESTS_ON, see: TRACE };
  static override readonly ownSchema: SchemaRecord = {
    do: field<string>(),
    how: field<string | Ref<KnowledgeObject>>(""),
    more: field<readonly string[]>([]),
    see: field<OneOrMany<Ref<KnowledgeObject>> | null>(null),
  };

  readonly do: string;
  readonly how: string | Ref<KnowledgeObject>;
  readonly more: readonly string[];
  readonly see: OneOrMany<Ref<KnowledgeObject>> | null;

  constructor(
    doOrInit: string | ({ do: string } & StepOptions),
    howOrOpts?: string | Ref<KnowledgeObject> | StepOptions,
    opts?: StepOptions,
  ) {
    super();
    if (typeof doOrInit === "string") {
      this.do = doOrInit;
      if (
        typeof howOrOpts === "string" ||
        typeof howOrOpts === "function" ||
        howOrOpts instanceof KnowledgeObject
      ) {
        this.how = howOrOpts;
        this.more = opts?.more ?? [];
        this.see = opts?.see ?? null;
      } else {
        this.how = howOrOpts?.how ?? "";
        this.more = howOrOpts?.more ?? [];
        this.see = howOrOpts?.see ?? null;
      }
    } else {
      this.do = doOrInit.do;
      this.how = doOrInit.how ?? "";
      this.more = doOrInit.more ?? [];
      this.see = doOrInit.see ?? null;
    }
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

export class Case extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc = "What to do in one situation: a row of a when-then table.";
  static override readonly relations: Record<string, Relation> = { see: TRACE };
  static override readonly ownSchema: SchemaRecord = {
    when: field<string>(),
    do: field<string>(),
    see: field<OneOrMany<Ref<KnowledgeObject>> | null>(null),
  };

  readonly when: string;
  readonly do: string;
  readonly see: OneOrMany<Ref<KnowledgeObject>> | null;

  constructor(
    whenOrInit: string | { when: string; do: string; see?: OneOrMany<Ref<KnowledgeObject>> | null },
    doText?: string,
    opts?: { see?: OneOrMany<Ref<KnowledgeObject>> | null },
  ) {
    super();
    if (typeof whenOrInit === "string") {
      if (doText === undefined) throw new TypeError("Case missing required argument: 'do'");
      this.when = whenOrInit;
      this.do = doText;
      this.see = opts?.see ?? null;
    } else {
      this.when = whenOrInit.when;
      this.do = whenOrInit.do;
      this.see = whenOrInit.see ?? null;
    }
  }

  override shown(_names: Names): string {
    return `when ${this.when}: ${this.do}`;
  }

  static renderRun(run: readonly unknown[], whole: KnowledgeObject): string[] {
    return ["| When | Do |", "| --- | --- |", ...(run as Case[]).map((c) => `| ${c.when} | ${c.do}${citeAll(c.see, whole)} |`)];
  }
}

interface QuestionOptions {
  more?: readonly string[];
  see?: OneOrMany<Ref<KnowledgeObject>> | null;
}

export class Question extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc = "A question the reader answers about their own work.";
  static override readonly relations: Record<string, Relation> = { see: TRACE };
  static override readonly ownSchema: SchemaRecord = {
    ask: field<string>(),
    more: field<readonly string[]>([]),
    see: field<OneOrMany<Ref<KnowledgeObject>> | null>(null),
  };

  readonly ask: string;
  readonly more: readonly string[];
  readonly see: OneOrMany<Ref<KnowledgeObject>> | null;

  constructor(askOrInit: string | ({ ask: string } & QuestionOptions), opts?: QuestionOptions) {
    super();
    if (typeof askOrInit === "string") {
      this.ask = askOrInit;
      this.more = opts?.more ?? [];
      this.see = opts?.see ?? null;
    } else {
      this.ask = askOrInit.ask;
      this.more = askOrInit.more ?? [];
      this.see = askOrInit.see ?? null;
    }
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

export class Rejected extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc = "An option weighed and not taken, with why: a row of a rejected-options table.";
  static override readonly relations: Record<string, Relation> = { see: TRACE };
  static override readonly ownSchema: SchemaRecord = {
    option: field<string>(),
    why: field<string>(),
    see: field<OneOrMany<Ref<KnowledgeObject>> | null>(null),
  };

  readonly option: string;
  readonly why: string;
  readonly see: OneOrMany<Ref<KnowledgeObject>> | null;

  constructor(
    optionOrInit: string | { option: string; why: string; see?: OneOrMany<Ref<KnowledgeObject>> | null },
    whyOrOpts?: string | { why: string; see?: OneOrMany<Ref<KnowledgeObject>> | null },
    opts?: { see?: OneOrMany<Ref<KnowledgeObject>> | null },
  ) {
    super();
    if (typeof optionOrInit === "string") {
      if (typeof whyOrOpts === "string") {
        this.option = optionOrInit;
        this.why = whyOrOpts;
        this.see = opts?.see ?? null;
      } else if (whyOrOpts && typeof whyOrOpts === "object") {
        this.option = optionOrInit;
        this.why = whyOrOpts.why;
        this.see = whyOrOpts.see ?? null;
      } else {
        throw new TypeError("Rejected missing required argument: 'why'");
      }
    } else {
      this.option = optionOrInit.option;
      this.why = optionOrInit.why;
      this.see = optionOrInit.see ?? null;
    }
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

export class Measure extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc =
    "One measured value, with its unit and how it was measured: a row of a measurements table.";
  static override readonly relations: Record<string, Relation> = { see: TRACE };
  static override readonly ownSchema: SchemaRecord = {
    what: field<string>(),
    value: field<unknown>(),
    unit: field<string>(""),
    method: field<string>(""),
    see: field<OneOrMany<Ref<KnowledgeObject>> | null>(null),
  };

  readonly what: string;
  readonly value: unknown;
  readonly unit: string;
  readonly method: string;
  readonly see: OneOrMany<Ref<KnowledgeObject>> | null;

  constructor(
    whatOrInit: string | ({ what: string; value: unknown } & MeasureOptions),
    value?: unknown,
    opts?: MeasureOptions,
  ) {
    super();
    if (typeof whatOrInit === "string") {
      this.what = whatOrInit;
      this.value = value;
      this.unit = opts?.unit ?? "";
      this.method = opts?.method ?? "";
      this.see = opts?.see ?? null;
    } else {
      this.what = whatOrInit.what;
      this.value = whatOrInit.value;
      this.unit = whatOrInit.unit ?? "";
      this.method = whatOrInit.method ?? "";
      this.see = whatOrInit.see ?? null;
    }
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

interface PrincipleOptions {
  because?: readonly (string | Ref<KnowledgeObject>)[];
  so?: readonly string[];
  see?: OneOrMany<Ref<KnowledgeObject>> | null;
}

export class Principle extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc =
    "A claim argued, not listed: `because` is the chain of premises that makes it hold, each following from the ones before, and `so` is what follows from it for the reader's action.";
  static override readonly relations: Record<string, Relation> = { because: RESTS_ON, see: TRACE };
  static override readonly ownSchema: SchemaRecord = {
    claim: field<string>(),
    because: field<readonly (string | Ref<KnowledgeObject>)[]>([]),
    so: field<readonly string[]>([]),
    see: field<OneOrMany<Ref<KnowledgeObject>> | null>(null),
  };

  readonly claim: string;
  readonly because: readonly (string | Ref<KnowledgeObject>)[];
  readonly so: readonly string[];
  readonly see: OneOrMany<Ref<KnowledgeObject>> | null;

  constructor(claimOrInit: string | ({ claim: string } & PrincipleOptions), opts?: PrincipleOptions) {
    super();
    if (typeof claimOrInit === "string") {
      this.claim = claimOrInit;
      this.because = opts?.because ?? [];
      this.so = opts?.so ?? [];
      this.see = opts?.see ?? null;
    } else {
      this.claim = claimOrInit.claim;
      this.because = claimOrInit.because ?? [];
      this.so = claimOrInit.so ?? [];
      this.see = claimOrInit.see ?? null;
    }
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

interface MeasureOptions {
  unit?: string;
  method?: string;
  see?: OneOrMany<Ref<KnowledgeObject>> | null;
}

export class Command extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc = "A shell command, written as it is run: a run of them is one code block.";
  static override readonly ownSchema: SchemaRecord = {
    line: field<string>(),
  };

  readonly line: string;

  constructor(lineOrInit: string | { line: string }) {
    super();
    this.line = typeof lineOrInit === "string" ? lineOrInit : lineOrInit.line;
  }

  override shown(_names: Names): string {
    return `\`${this.line}\``;
  }

  static renderRun(run: readonly unknown[], _whole: KnowledgeObject): string[] {
    return ["```bash", ...(run as Command[]).map((c) => c.line), "```"];
  }
}

export class Code extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc =
    "A block of code in its own language, written as the reader would write it: each element is one fenced block.";
  static override readonly ownSchema: SchemaRecord = {
    language: field<string>(),
    lines: field<readonly string[]>(),
  };

  readonly language: string;
  readonly lines: readonly string[];

  constructor(languageOrInit: string | { language: string; lines: readonly string[] }, lines?: readonly string[]) {
    super();
    if (typeof languageOrInit === "string") {
      if (!lines) throw new TypeError("Code missing required argument: 'lines'");
      this.language = languageOrInit;
      this.lines = lines;
    } else {
      this.language = languageOrInit.language;
      this.lines = languageOrInit.lines;
    }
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
export class Unknown extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc =
    "A reason not yet known: satisfies `because` while warning in every briefing until replaced or removed.";
  static override readonly ownSchema: SchemaRecord = {
    note: field<string>(""),
  };

  readonly note: string;

  constructor(noteOrInit: string | { note?: string } = "") {
    super();
    this.note = typeof noteOrInit === "string" ? noteOrInit : (noteOrInit.note ?? "");
  }

  override shown(_names: Names): string {
    return this.note ? `unknown: ${this.note}` : "unknown";
  }
}
