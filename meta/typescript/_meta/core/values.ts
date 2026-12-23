/** The elements that carry a value: a measurement, a command, code, a size debt and an unknown reason. */

import { Element, citeAll, showItem } from "./element.ts";
import { field, type SchemaRecord } from "./fields.ts";
import { KnowledgeObject, RESTS_ON, Relation, TRACE, type Names, type OneOrMany, type Ref } from "./model.ts";

interface MeasureOptions {
  unit?: string;
  method?: string;
  see?: OneOrMany<Ref<KnowledgeObject>> | null;
}

export class Measure extends Element {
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

  static override renderRun(run: readonly unknown[], whole: KnowledgeObject): string[] {
    return [
      "| Measured | Value | How |",
      "| --- | --- | --- |",
      ...(run as Measure[]).map(
        (m) => `| ${m.what} | ${String(m.value)}${m.unit ? " " + m.unit : ""} | ${m.method}${citeAll(m.see, whole)} |`,
      ),
    ];
  }
}

export class Command extends Element {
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

  static override renderRun(run: readonly unknown[], _whole: KnowledgeObject): string[] {
    return ["```bash", ...(run as Command[]).map((c) => c.line), "```"];
  }
}

export class Code extends Element {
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

  static override renderRun(run: readonly unknown[], _whole: KnowledgeObject): string[] {
    const out: string[] = [];
    (run as Code[]).forEach((code, idx) => {
      if (idx > 0) out.push("");
      out.push(`\`\`\`${code.language}`, ...code.lines, "```");
    });
    return out;
  }
}

export class Oversize extends Element {
  static override readonly doc =
    "A file's size debt: the Debt that carries it, and the exact line count carried.";
  static override readonly relations: Record<string, Relation> = { debt: RESTS_ON };
  static override readonly ownSchema: SchemaRecord = {
    debt: field<Ref<KnowledgeObject>>(),
    lines: field<number>(),
  };

  readonly debt: Ref<KnowledgeObject>;
  readonly lines: number;

  constructor(
    debtOrInit: Ref<KnowledgeObject> | { debt: Ref<KnowledgeObject>; lines: number },
    lines?: number,
  ) {
    super();
    const init =
      debtOrInit instanceof KnowledgeObject || typeof debtOrInit !== "object"
        ? { debt: debtOrInit, lines }
        : debtOrInit;
    if (init.lines === undefined) throw new TypeError("Oversize missing required argument: 'lines'");
    this.debt = init.debt;
    this.lines = init.lines;
  }

  override shown(names: Names): string {
    return `${this.lines} lines, ${showItem(names, this.debt)}`;
  }
}

export class Unknown extends Element {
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
