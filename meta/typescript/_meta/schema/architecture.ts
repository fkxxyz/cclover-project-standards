/** The software architecture: constraints, actors, strategies, modules and what else arc42 asks for. */

import { field } from "../core/fields.ts";
import { globMatch, missingPath, normRel, projectFiles } from "../core/files.ts";
import { commandFiles } from "../core/imports.ts";
import {
  COMPOSITION,
  CodeObject,
  KnowledgeObject,
  RESTS_ON,
  SATISFY,
  TRACE,
  USE,
  many,
  registerClass,
  resolve,
  type Ref,
  type RunKind,
} from "../core/model.ts";
import { Rejected } from "../core/elements.ts";
import { cpMod, pathMod } from "../core/node.ts";
import { ROOT, currentGraph, scanned } from "../core/runtime.ts";
import { Criterion, Feature, Goal, Quality, Story } from "./requirements.ts";

export type ReasonItem = Ref<KnowledgeObject>;

export class Constraint extends KnowledgeObject.with(
  {
    because: field<readonly ReasonItem[]>(),
    // one sentence: how the requirement it names would fail without it
    why: field<string>(""),
    tests: field<readonly string[]>([]),
  },
  { relations: { because: RESTS_ON } },
) {
  static override question = "What may the design not choose freely, and why?";
  static override chapter = [2];
  static override collect = true;
  static override reasoned = "because";
  static override anywhere = true;
}
registerClass(Constraint);

/** A concern a change touches, holding the requirements that bind it and when a change reads them. */
export class Topic extends KnowledgeObject.with(
  {
    holds: field<readonly Ref<KnowledgeObject>[]>(),
  },
  { relations: { holds: TRACE } },
) {
  static override question = "Which requirements does one concern bind, and when does a change read them?";
  static override anywhere = true; // belongs to no module: it points across the requirements it groups

  override check(): string[] {
    const allowed = (item: unknown): boolean =>
      item instanceof Goal ||
      item instanceof Quality ||
      item instanceof Feature ||
      item instanceof Story ||
      item instanceof Criterion ||
      item instanceof Constraint;
    return many(this.holds)
      .map(resolve)
      .filter((item) => !allowed(item))
      .map((item) => `holds ${(item as { constructor?: { name?: string } })?.constructor?.name ?? typeof item}, which is not a requirement or constraint`);
  }
}
registerClass(Topic);

export abstract class Actor extends CodeObject.with(
  {
    uses: field<readonly Ref<KnowledgeObject>[]>([]),
  },
  { relations: { uses: RESTS_ON } },
) {
  static override question =
    "Who or what outside the system exchanges information with it, never those who build or maintain it?";
  static override chapter = [3];
}
registerClass(Actor);

export class Strategy extends KnowledgeObject.with(
  {
    because: field<readonly ReasonItem[]>(),
    why: field<string>(""),
  },
  { relations: { because: RESTS_ON } },
) {
  static override question = "Which fundamental approach shapes the system, and what does it rest on?";
  static override chapter = [4];
  static override collect = true;
  static override reasoned = "because";
  static override grounded = true;
  static override anywhere = true;
}
registerClass(Strategy);

export abstract class Module extends CodeObject.with(
  {
    parent: field<Ref<Module> | null>(null),
    depends_on: field<readonly Ref<KnowledgeObject>[]>([]),
    because: field<readonly ReasonItem[]>([]),
    satisfies: field<readonly Ref<KnowledgeObject>[]>([]),
    // globs of the code files its code loads by name, a framework loads or a tool reads as its config
    entries: field<readonly string[]>([]),
  },
  {
    relations: {
      parent: COMPOSITION,
      depends_on: USE,
      because: RESTS_ON,
      satisfies: SATISFY,
    },
  },
) {
  static override question = "What is this part of the system responsible for? (the summary)";
  static override chapter = [5];
  static override acyclic = true;

  owns(_path: string): number {
    return 0;
  }

  override entryFiles(): [string, readonly string[]] {
    return ["`entries` of", projectFiles().filter((p) => this.entries.some((g) => globMatch(p, g)))];
  }
}
registerClass(Module);

/** What renders a run of commands among a section's items: one code block. */
const COMMAND_BLOCK: RunKind = {
  renderRun: (run) => ["```bash", ...(run as Command[]).map((c) => c.line), "```"],
};

/** What a module provides to be run. A guide or page cites it where it would write the command. */
export abstract class Command extends CodeObject.with(
  {
    of: field<Ref<Module>>(),
    line: field<string>(), // as it is typed, each placeholder written `<name>`
  },
  { relations: { of: COMPOSITION } },
) {
  static override question = "Which command does a module provide, and how is it typed?";
  static override chapter = [5];

  override tag(): string {
    return this.line;
  }

  override entryFiles(): [string, readonly string[]] {
    return ["the line of", commandFiles(this.line)];
  }

  override cite(_whole: KnowledgeObject): string {
    return `\`${this.line}\``;
  }

  override runKind(): RunKind {
    return COMMAND_BLOCK;
  }
}
registerClass(Command);

/** The `--flag` names a command line carries, each once. */
export function flagsOf(text: string): string[] {
  return [...new Set(text.match(/(?<![\p{L}\p{N}_-])--[A-Za-z0-9][A-Za-z0-9_-]*/gu) ?? [])];
}

/** A command line's words up to its first flag, placeholder or optional part: what every use of it starts with.
 * The `-m` that gives Python its module is part of the program, not a flag. */
export function leadingWords(line: string): string[] {
  const words = line.split(/\s+/).filter(Boolean);
  const isModule = (w: string, i: number) => i === 1 && w === "-m" && /^python3?$/.test(words[0]!);
  const end = words.findIndex((w, i) => !isModule(w, i) && (w.startsWith("-") || w.startsWith("[") || w.includes("<")));
  return end < 0 ? words : words.slice(0, end);
}

/** [exit status, output] of the words run with `--help` in the project's root, or why there is none. */
function helpOf(words: readonly string[]): [number | null, string] | string {
  const done = cpMod.spawnSync(words[0]!, [...words.slice(1), "--help"], {
    cwd: ROOT,
    stdio: ["ignore", "pipe", "pipe"],
    encoding: "utf-8",
    timeout: 10_000,
  });
  if (done.error) return done.error.code === "ETIMEDOUT" ? "did not end within 10 s" : "cannot run";
  return [done.status, done.stdout + done.stderr];
}

/** `helpOf` without blocking: [exit status, output] of a run that succeeds within the timeout, or else null. */
function helpAside(words: readonly string[], timeout: number): Promise<[number, string] | null> {
  return new Promise((done) => {
    const child = cpMod.spawn(words[0]!, [...words.slice(1), "--help"], { cwd: ROOT, stdio: ["ignore", "pipe", "pipe"] });
    let out = "";
    let err = "";
    const end = (found: [number, string] | null) => {
      clearTimeout(timer);
      done(found);
    };
    const timer = setTimeout(() => {
      child.kill("SIGKILL");
      child.stdout.destroy();
      child.stderr.destroy();
      end(null);
    }, timeout);
    child.stdout.setEncoding("utf-8").on("data", (chunk) => (out += chunk));
    child.stderr.setEncoding("utf-8").on("data", (chunk) => (err += chunk));
    child.on("error", () => end(null));
    child.on("close", (status) => end(status === 0 ? [0, out + err] : null));
  });
}

/** A command verified through its help: the line's leading words run with `--help`, so declare one only for a program
 * that answers `--help` by printing, as one that ignores the flag would really run. A subclass may check more. */
export class HelpCommand extends Command {
  override check(): string[] {
    const line = this.line;
    const words = leadingWords(line);
    if (!words.length) return [`\`${line}\` starts with no program to run`];
    const found = scanned(`help\0${words.join("\0")}`, () => helpOf(words));
    const asked = `\`${words.join(" ")} --help\``;
    if (typeof found === "string") return [`${asked} ${found}, so \`${line}\` is not verified`];
    const [status, output] = found;
    if (status !== 0) {
      const ended = status === null ? "was killed" : `exits ${status}`;
      return [`${asked} ${ended}, so \`${line}\` is not verified`];
    }
    const shown = flagsOf(output);
    return flagsOf(line)
      .filter((flag) => !shown.includes(flag))
      .map((flag) => `${asked} names no \`${flag}\`, which \`${line}\` uses`);
  }
}
registerClass(HelpCommand);

/** A head start on their checks: runs the helps at once and keeps only those that succeeded within the limit. Any other
 * runs again inside its check, alone, so that load fails no slow help. */
export async function runHelpTogether(commands: readonly HelpCommand[], limitSeconds: number | null): Promise<void> {
  const timeout = Math.min(10, limitSeconds ?? 10) * 1000;
  const asked = new Map(commands.map((c) => leadingWords(c.line)).map((words) => [words.join("\0"), words]));
  asked.delete("");
  const queue = [...asked];
  const worker = async () => {
    for (let next = queue.shift(); next; next = queue.shift()) {
      const [key, words] = next;
      const found = await helpAside(words, timeout);
      if (found) scanned(`help\0${key}`, () => found);
    }
  };
  await Promise.all(Array.from({ length: 8 }, worker));
}

export class Scenario extends KnowledgeObject.with(
  {
    involves: field<readonly Ref<KnowledgeObject>[]>(),
    serves: field<readonly Ref<KnowledgeObject>[]>([]),
    tests: field<readonly string[]>([]),
  },
  { relations: { involves: RESTS_ON, serves: RESTS_ON } },
) {
  static override question = "How do the parts interact at runtime in an important case?";
  static override chapter = [6];
  static override reasoned = "serves";
  static override grounded = true;

  override check(): string[] {
    const names = currentGraph().nameOf;
    return many(this.serves)
      .map(resolve)
      .filter((t): t is KnowledgeObject => t instanceof KnowledgeObject)
      .filter((t) => !(t instanceof Criterion || t instanceof Quality))
      .map((t) => `serves ${names.get(t)}: a Scenario's \`serves\` names only a Criterion or Quality`);
  }
}
registerClass(Scenario);

export class Node extends KnowledgeObject.with(
  {
    runs: field<readonly Ref<KnowledgeObject>[]>([]),
  },
  { relations: { runs: RESTS_ON } },
) {
  static override question = "What role does a machine play when the system is deployed? (bound values stay in Environment)";
  static override chapter = [7];
}
registerClass(Node);

export class Concept extends KnowledgeObject.with(
  {
    rule: field<string>(),
    because: field<readonly ReasonItem[]>(),
    why: field<string>(""),
    tests: field<readonly string[]>([]),
  },
  { relations: { because: RESTS_ON } },
) {
  static override question = "Which practice do many modules follow, and what does it require?";
  static override chapter = [8];
  static override collect = true;
  static override reasoned = "because";
  static override grounded = true;

  override prose(): string[] {
    return [this.rule, ...super.prose()];
  }

  override binding(): string[] {
    return [this.rule];
  }

  override entry(): readonly string[] {
    return [...this.binding(), ...(this.why.trim() ? [`why: ${this.why}`] : [])];
  }
}
registerClass(Concept);

export class Decision extends KnowledgeObject.with(
  {
    because: field<readonly ReasonItem[]>(),
    options: field<readonly (string | Rejected | Ref<KnowledgeObject>)[]>(),
    why: field<string>(""),
    tests: field<readonly string[]>([]),
  },
  { relations: { because: RESTS_ON, options: TRACE } },
) {
  static override question = "What was chosen, among which options, and because of which premises?";
  static override chapter = [9];
  static override collect = true;
  static override acyclic = true;
  static override reasoned = "because";
  static override grounded = true;

  override check(): string[] {
    const found: string[] = [];
    this.options.forEach((raw, i) => {
      const option = resolve(raw);
      if (typeof option === "string") {
        found.push(
          `options[${i}] is a plain string: write Rejected(option, why) with why it lost, or reference the object`,
        );
      } else if (option instanceof Rejected && !option.why.trim()) {
        found.push(`options[${i}] is a Rejected with no why: say why it lost`);
      }
    });
    return found;
  }

  override binding(): string[] {
    const rejected = this.options.map((raw) => {
      const o = resolve(raw);
      if (typeof o === "string") return o;
      if (o instanceof Rejected) return o.option;
      return (o as KnowledgeObject).summary;
    });
    return rejected.length ? [`rejected: ${rejected.join("; ")}`] : [];
  }
}
registerClass(Decision);

export class Debt extends KnowledgeObject.with(
  {
    concerns: field<readonly Ref<KnowledgeObject>[]>(),
  },
  { relations: { concerns: RESTS_ON } },
) {
  static override question = "What known cost is carried, and when is it worth paying?";
  static override chapter = [11];
  static override cascades = false;
}
registerClass(Debt);

export class Term extends KnowledgeObject {
  static override question = "What does a word mean in this project?";
  static override chapter = [12];
  static override anywhere = true;
}
registerClass(Term);

export class Evidence extends KnowledgeObject.with({
  material: field<string>(),
}) {
  static override question = "What measurement or finding supports a decision?";
  static override collect = true;
  static override acyclic = true;
  static override cascades = false;

  override check(): string[] {
    return missingPath(this.material);
  }

  override coveredPaths(): string[] {
    const material = normRel(this.material);
    // the entry's own directory: beside `topic.md` the directory `topic/`, around `topic/README.md` that directory
    const home =
      pathMod.basename(material) === "README.md"
        ? pathMod.dirname(material)
        : material.slice(0, material.length - pathMod.extname(material).length);
    return [material, (home || ".") + "/"];
  }
}
registerClass(Evidence);

export function rootOf(mod: Module): Module {
  let cur = mod;
  while (resolve(cur.parent) instanceof Module) {
    cur = resolve(cur.parent) as Module;
  }
  return cur;
}

export function above(mod: Module): Module[] {
  const out: Module[] = [];
  let cur = mod;
  while (resolve(cur.parent) instanceof Module) {
    cur = resolve(cur.parent) as Module;
    out.push(cur);
  }
  return out;
}
