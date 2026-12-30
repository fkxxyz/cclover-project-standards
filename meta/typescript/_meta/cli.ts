/** The commands, the loading of a project's package, and `main`. */

import { evaluate } from "./checks/evaluate.ts";
import { isSequenceProblem } from "./checks/shape.ts";
import { pathExists, readText, relativePath, safeRealpath, toPosix } from "./core/files.ts";
import { Element } from "./core/element.ts";
import { KnowledgeObject, classes, registerClassChain } from "./core/model.ts";
import { cpMod, fail, fs, osMod, pathMod, printLine, proc, urlMod } from "./core/node.ts";
import { COMMANDS, PACKAGE, Project, ROOT, activate, isMeta } from "./core/runtime.ts";
import { cmpStr } from "./core/text.ts";
import { Graph } from "./graph.ts";
import * as control from "./schema/control.ts";
import { Generated, Guide, guideName, sectionNumbers, unprintable } from "./schema/documents.ts";
import { GOVERNANCE_KIND_LIST } from "./schema/governance.ts";
import { areaLines, whereLines } from "./views/areas.ts";
import { briefingText, firstLayer } from "./views/briefing.ts";
import { checkText, failureGroups, kindLines } from "./views/failures.ts";
import { describeTypes, show, showField } from "./views/inspect.ts";
import * as queries from "./views/queries.ts";
import { listing } from "./views/tree.ts";

export function importError(err: unknown): string {
  const e = err as { constructor?: { name?: string }; message?: string; stack?: string };
  const eName = e?.constructor?.name ?? "Error";
  const eMsg = e?.message ?? String(err);
  let where = "";
  const stack = e?.stack ?? "";
  const frameMatches = [...stack.matchAll(/(?:file:\/\/\/[^\s):]+|\/[^\s):]+):(\d+)(?::\d+)?/g)];
  for (let i = 0; i < frameMatches.length; i++) {
    const m = frameMatches[i]!;
    const rawBlock = m[0]!;
    const lineNo = m[1]!;
    const rawFile = rawBlock.slice(0, rawBlock.indexOf(`:${lineNo}`));
    const absFile = rawFile.startsWith("file://") ? urlMod.fileURLToPath(rawFile) : rawFile;
    const base = pathMod.basename(absFile);
    const rel = relativePath(absFile);
    if (!isMeta(absFile) && base !== "main.ts" && rel !== absFile) {
      where = `${rel}:${lineNo}: `;
      break;
    }
  }
  return `IMPORT ERROR, fix this first\n${where}${eName}: ${eMsg}`;
}

/** Whether an exception rose while a module of the knowledge package was being imported: the stack then holds the top
 * level of one of its files, unnamed and not awaited, or heads with the file that failed to link. */
function whileImporting(err: unknown): boolean {
  const stack = (err as { stack?: string })?.stack ?? "";
  return [...stack.matchAll(/^(?:\s+at )?(file:\/\/\S+?)(?::\d+)+$/gm)].some((m) => {
    const file = urlMod.fileURLToPath(m[1]!);
    return file.startsWith(PACKAGE + pathMod.sep) && !isMeta(file) && pathMod.basename(file) !== "main.ts";
  });
}

/** Makes an import that fails before `main` runs, in a package with its own entry code, read as one `main` meets. An
 * import that `main.ts` states itself fails before any code runs, so Node reports that one. */
export function reportImportErrors(): void {
  proc.on("uncaughtException", (err) => {
    if (whileImporting(err)) printLine(importError(err));
    else proc.stderr.write(`${(err as { stack?: string })?.stack ?? String(err)}\n`);
    proc.exit(1);
  });
}

function walkKnowledgeModules(dir: string): string[] {
  const out: string[] = [];
  const entries = fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => cmpStr(a.name, b.name));
  for (const entry of entries) {
    if (entry.name.startsWith(".")) continue;
    const full = pathMod.join(dir, entry.name);
    if (entry.isDirectory()) {
      out.push(...walkKnowledgeModules(full));
    } else if (entry.isFile() && entry.name.endsWith(".ts") && !entry.name.endsWith(".d.ts")) {
      out.push(safeRealpath(full));
    }
  }
  return out;
}

export async function load(project: Project): Promise<Graph> {
  if (!(project instanceof Project)) {
    throw new Error("knowledge/main.ts defines no `project = new Project(...)`");
  }
  const pkgDir = PACKAGE;
  const mainFile = safeRealpath(pathMod.join(pkgDir, "main.ts"));
  const files = walkKnowledgeModules(pkgDir).filter((f) => !isMeta(f) && f !== mainFile);
  const bound = new Map<KnowledgeObject, string[]>(
    Object.entries(control).map(([key, val]) => [val, [`control.${key}`]]),
  );

  for (const file of files) {
    const rel = toPosix(pathMod.relative(pkgDir, file)).replace(/\.ts$/, "");
    const modPrefix = (rel.endsWith("/index") ? rel.slice(0, -6) : rel).replace(/\//g, ".");
    const ns = (await import(urlMod.pathToFileURL(file).href)) as Record<string, unknown>;
    for (const [key, val] of Object.entries(ns)) {
      if (typeof val === "function" && val.prototype instanceof KnowledgeObject) {
        registerClassChain(val);
      } else if (typeof val === "function" && val.prototype instanceof Element) {
        Element.register(val);
      } else if (val instanceof KnowledgeObject && val.definedIn() === file) {
        const list = bound.get(val) ?? [];
        list.push(`${modPrefix}.${key}`);
        bound.set(val, list);
      }
    }
  }

  const graph = new Graph(bound, pathMod.join(pkgDir, "main.ts"));
  activate(graph, project);
  return graph;
}

/** The installed standards skill, whose guides every project reads at the moments of a task, or null.
 *
 * `CCLOVER_STANDARDS`, when set, names it and nothing else is tried, so a test can pin the answer.
 */
function standardsDir(): string | null {
  const named = proc.env["CCLOVER_STANDARDS"];
  const homes =
    named !== undefined
      ? [named]
      : [".agents", ".claude"].map((agent) =>
          pathMod.join(osMod.homedir(), agent, "skills", "cclover-project-standards"),
        );
  for (const home of homes) {
    if (fs.existsSync(pathMod.join(home, "knowledge", "__main__.py")) && fs.realpathSync(home) !== fs.realpathSync(ROOT)) {
      return home;
    }
  }
  return null;
}

function registerCommand(
  usage: string,
  does: string,
  arity: readonly [number, number],
  run: (graph: Graph, project: Project, args: readonly string[]) => Promise<void> | void,
): void {
  const name = usage ? usage.split(" ")[0]! : "";
  COMMANDS.set(name, { usage, does, arity, run });
}

function helpText(): string {
  return [...COMMANDS.values()].map(({ usage, does }) => `${usage || "(none)"}: ${does}`).join("\n");
}

registerCommand(
  "",
  "Prints the first layer: goals and standards in full, the areas, the agent guides, the requirements topics, how to ask further, and the health.",
  [0, 0],
  async (graph, project) => {
    const [found, warned] = await evaluate(graph, project, project.check_timeout);
    printLine(briefingText(graph, firstLayer(graph, project), found, warned, project.command));
  },
);

registerCommand(
  "check [n] [prefix]",
  "Lists every failure and then every warning, or opens one failure kind in full, and exits non-zero when anything fails.",
  [0, 2],
  async (graph, project, args) => {
    const [found, warned] = await evaluate(graph, project, null);
    if (args.length) {
      const number = Number(args[0]);
      if (!Number.isInteger(number)) fail(`not a failure kind number: ${args[0]}`);
      const group = failureGroups(graph, found).find((g) => g.index === number);
      if (!group) fail(`no failure kind ${number}`);
      printLine(kindLines(graph, group, project.command, args[1] ?? "").join("\n"));
      proc.exit(found.length ? 1 : 0);
    }
    printLine(checkText(graph, found, warned, project.command, closing(found, project.command)));
    proc.exit(found.length ? 1 : 0);
  },
);

/** What to do when every failure is a node over the limit or a name segment ending in a sequence number. */
function closing(found: ReadonlyArray<readonly [string, string]>, cmd: string): string[] {
  if (found.length && found.every(([subject, problem]) => subject.endsWith(" node") || isSequenceProblem(problem))) {
    return [`What to do: \`${cmd} guide over_limit\``];
  }
  return [];
}

registerCommand(
  "types [group|name]",
  "Groups every class and element by the file that defines it, with the relations; a group lists its classes with their questions, a class, element or relation opens with its fields, flags and relations.",
  [0, 1],
  (_graph, _project, args) => {
    printLine(describeTypes(args[0]));
  },
);

registerCommand(
  "render",
  "Writes every rendered file whose content differs from its objects, and names them.",
  [0, 0],
  (graph, project) => {
    const generated = graph.objs.filter((o): o is Generated => o instanceof Generated);
    const texts = generated.map((obj) => printed(project, obj.path, obj, () => obj.render()));
    const written: string[] = [];
    generated.forEach((obj, i) => {
      const text = texts[i]!;
      const abs = pathMod.join(ROOT, obj.path);
      if (!pathExists(obj.path) || readText(obj.path) !== text) {
        fs.mkdirSync(pathMod.dirname(abs), { recursive: true });
        fs.writeFileSync(abs, text, "utf-8");
        written.push(obj.path);
      }
    });
    printLine(written.length ? written.map((p) => `wrote ${p}`).join("\n") : "every rendered file is current");
  },
);

/** `compose()`, refused with a clean error when `whole` cannot be printed. */
function printed(project: Project, what: string, whole: Guide | Generated, compose: () => string): string {
  const hint = `${what} cannot be printed, run \`${project.command} check\``;
  let broken: string[];
  try {
    broken = unprintable(whole);
    if (!broken.length) return compose();
  } catch (err: unknown) {
    const e = err as { constructor?: { name?: string }; message?: string };
    fail(`${hint}: ${e?.constructor?.name ?? "Error"}: ${e?.message ?? String(err)}`);
  }
  return fail(`${hint}: ${broken[0]}`);
}

/** [guide name, section number] from `guide <name>[.<n>] [n]`: the dotted form is one argument, so an older
 * meta-code's fallthrough forwards the section number too. */
function guideArgs(args: readonly string[]): [string, number | null] {
  const dot = args[0]!.lastIndexOf(".");
  const base = dot > 0 ? args[0]!.slice(0, dot) : args[0]!;
  const tail = dot > 0 ? args[0]!.slice(dot + 1) : "";
  const dotted = base && /^\d+$/.test(tail) ? Number(tail) : null;
  const name = dotted === null ? args[0]! : base;
  if (args.length === 2) {
    if (!/^\d+$/.test(args[1]!)) fail(`invalid section number: ${args[1]}`);
    return [name, Number(args[1])];
  }
  return [name, dotted];
}

registerCommand(
  "guide <name> [n]",
  "Prints a guide as Markdown, named by the last part of its object's name; with a section number, that section alone.",
  [1, 2],
  (graph, project, args) => {
    const [name, number] = guideArgs(args);
    const guides = graph.objs
      .filter((o): o is Guide => o instanceof Guide)
      .sort((a, b) => cmpStr(guideName(a), guideName(b)));
    let hits = guides.filter((g) => guideName(g) === name);
    if (!hits.length && graph.matches(name).some((obj) => obj instanceof Guide)) {
      const obj = graph.find(name);
      if (!(obj instanceof Guide)) fail(`not a guide: ${name}`);
      hits = [obj];
    }
    if (hits.length === 1) {
      const guide = hits[0]!;
      const sections = sectionNumbers(guide).size;
      if (number !== null && !(number >= 1 && number <= sections)) {
        fail(`no section ${number} in ${name}: it has ${sections}`);
      }
      proc.stdout.write(printed(project, `guide ${name}`, guide, () => guide.markdown(number)));
      return;
    }
    const own = guides.map(guideName).join(", ") || "none";
    const standards = standardsDir();
    if (standards === null) {
      fail(
        `no guide ${name}; guides: ${own}; the standards skill's guides were not found: install it under ` +
          "~/.agents/skills or ~/.claude/skills, or set CCLOVER_STANDARDS to its directory",
      );
    }
    const found = cpMod.spawnSync("python3", ["-m", "knowledge", "guide", ...args], {
      cwd: standards,
      encoding: "utf-8",
    });
    if (found.status === 0) {
      proc.stdout.write(found.stdout);
      return;
    }
    const message = found.stderr.trim();
    const cut = message.lastIndexOf("guides: ");
    fail(`no guide ${name}; guides: ${own}; standards skill guides: ${(cut < 0 ? "" : message.slice(cut + 8)) || "none"}`);
  },
);

registerCommand(
  "requirements [name] [prefix]",
  "Prints every requirement and constraint that binds a change, or the topics to read them by when they do not fit; a topic opens what it holds, a feature its sub-features and stories, a story its criteria and modules, a situation the stories in it.",
  [0, 2],
  (graph, _project, args) => {
    printLine(queries.requirementsView(graph, args).join("\n"));
  },
);

registerCommand(
  "governance [kind] [prefix]",
  "Prints repository governance: standards, placements, automated rules and managed files; given a kind (`layout`, `workflow`, `knowledge`), only that pillar.",
  [0, 2],
  (graph, project, args) => {
    const hit = args.length ? GOVERNANCE_KIND_LIST.find((k) => k.value === args[0]) : undefined;
    const kind = hit ?? null;
    const prefix = (hit ? args[1] : args[0]) ?? "";
    if (prefix && !graph.objs.some((o) => graph.nameOf.get(o)!.startsWith(prefix))) {
      fail(`unknown governance kind or name ${prefix}; kinds: ${GOVERNANCE_KIND_LIST.map((k) => k.value).join(", ")}`);
    }
    printLine(listing(...queries.governanceSpec(graph, project, kind), prefix).join("\n"));
  },
);

registerCommand(
  "area <module|system> [guide[.n]|Class|n] [prefix]",
  "Prints a module's node: its guide directory, actors, numbered requirements with counts, and counted objects and parts; `guide` opens its developer guide, a number opens that requirement, a class lists its objects, `system` prints counts per class.",
  [1, 3],
  (graph, _project, args) => {
    printLine(areaLines(graph, args[0]!, args[1] ?? null, args[2] ?? "").join("\n"));
  },
);

registerCommand(
  "where <path> [n|prefix]",
  "Names the module chain of a file with each module's counts, and prints the rules naming it in full, or opens a numbered requirement or the rules under a prefix.",
  [1, 2],
  (graph, _project, args) => {
    const cleanPath = relativePath(args[0]!).replace(/^\.\//, "").replace(/\/+$/, "");
    printLine(whereLines(graph, cleanPath, args[1] ?? null).join("\n"));
  },
);

registerCommand(
  "show <name> [field]",
  "Prints every field, relation and dependent count of an object named by name or unique summary or rule phrase, folding a list field the node would not fit; with a field name, lists its items one line each.",
  [1, 2],
  (graph, _project, args) => {
    const obj = graph.find(args[0]!);
    const lines = args.length > 1 ? showField(graph, obj, args[1]!) : show(graph, obj);
    printLine(lines.join("\n"));
  },
);

registerCommand(
  "list <class> [prefix]",
  "Prints the objects of a class by name, folded by name segments.",
  [1, 2],
  (graph, _project, args) => {
    const known = classes();
    const cls = known.find((c) => c.name === args[0]);
    if (!cls) {
      fail(`no class ${args[0]}; classes: ${known.map((c) => c.name).sort(cmpStr).join(", ")}`);
    }
    printLine(listing(...queries.classSpec(graph, cls), args[1] ?? "").join("\n"));
  },
);

registerCommand(
  "dependents <name> [prefix]",
  "Prints everything resting on an object named by name or unique summary or rule phrase, directly or not, each with its distance, for judging a change to a premise.",
  [1, 2],
  (graph, _project, args) => {
    printLine(listing(...queries.dependentsSpec(graph, graph.find(args[0]!)), args[1] ?? "").join("\n"));
  },
);

registerCommand(
  "chain <name> [prefix]",
  "Prints what rests directly on an object, each with how many rest on it, so each is opened by its own `chain`.",
  [1, 2],
  (graph, _project, args) => {
    printLine(listing(...queries.chainSpec(graph, graph.find(args[0]!)), args[1] ?? "").join("\n"));
  },
);

registerCommand("help", "Describes every command.", [0, 0], () => {
  printLine(helpText());
});

export async function main(project: Project, argv?: readonly string[]): Promise<void> {
  const rawArgs = argv ?? proc.argv.slice(2);
  const command = rawArgs[0] ?? "";
  const args = rawArgs.slice(1);
  const entry = COMMANDS.get(command);
  if (!entry || args.length < entry.arity[0] || args.length > entry.arity[1]) {
    fail(`unknown command or arguments; the commands are:\n${helpText()}`);
  }
  let graph: Graph;
  try {
    graph = await load(project);
  } catch (err: unknown) {
    printLine(importError(err));
    return proc.exit(1);
  }
  await entry.run(graph, project, args);
  proc.exit(0);
}
