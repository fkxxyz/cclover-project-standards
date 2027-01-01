/** The one home of ambient state: where the project is, its settings, and the state of this run. */

import { fs, pathMod, urlMod } from "./node.ts";

const RUNTIME_FILE = fs.realpathSync(urlMod.fileURLToPath(import.meta.url));
/** The meta-code's own directory, the knowledge package holding it, and the project's root. */
const META: string = pathMod.dirname(pathMod.dirname(RUNTIME_FILE));
export const PACKAGE: string = pathMod.dirname(META);
export const ROOT: string = pathMod.dirname(PACKAGE);
/** Characters one agent-facing node may print; not configurable, a node over it fails the check. */
export const NODE_LIMIT = 6000;
/** The one sentence every finding of something over a size limit carries. */
export const DESIGN_FAULT =
  "This is no simple error but a design fault, a refactoring signal: solve it by redesigning from its purpose; " +
  "trimming, folding, splitting or exempting to pass it is no fix; tell the user first when that reaches beyond your task.";

/** The failures of checks cut off at their time limit: what they would have found is unknown. */
export const OVERRUNS = new WeakSet<object>();

export function isMeta(file: string): boolean {
  return file.startsWith(META + pathMod.sep);
}

export interface ProjectInit {
  name: string;
  check_timeout?: number;
  reason_limit?: number | null;
  command?: string;
}

export class Project {
  readonly name: string;
  readonly check_timeout: number;
  readonly reason_limit: number | null;
  readonly command: string;

  constructor(init: ProjectInit) {
    const known = ["name", "check_timeout", "reason_limit", "command"];
    for (const key of Object.keys(init)) {
      if (!known.includes(key)) throw new TypeError(`Project got an unexpected property: '${key}'`);
    }
    this.name = init.name;
    this.check_timeout = init.check_timeout ?? 3;
    this.reason_limit = init.reason_limit === undefined ? 20 : init.reason_limit;
    this.command = init.command ?? "node knowledge/main.ts";
  }
}

/** What the layers up to the graph's need of it; `graph.Graph` implements it. */
export interface LoadedGraph {
  readonly objs: readonly any[];
  readonly modules: readonly any[];
  readonly nameOf: ReadonlyMap<any, string>;
  /** The module that claims a project-relative path most specifically, or null. */
  owner(path: string): any;
  /** The module and every part below it, at any depth. */
  within(area: any): Set<any>;
  /** The code files no entry reaches. */
  unused(): string[];
}

interface Run {
  graph: LoadedGraph | null;
  project: Project | null;
  cache: Map<unknown, unknown> | null; // scans shared within one evaluation
  created: any[]; // every knowledge object, in the order it was created
  classes: Set<any>; // every class of knowledge object
}

const run: Run = { graph: null, project: null, cache: null, created: [], classes: new Set() };

/** The knowledge system's own commands by name; `cli.ts` fills it. */
export const COMMANDS = new Map<string, CommandEntry>();

export interface CommandEntry {
  readonly usage: string;
  readonly does: string;
  readonly arity: readonly [number, number];
  readonly run: (graph: any, project: Project, args: readonly string[]) => Promise<void> | void;
}

export function created(): any[] {
  return run.created;
}

export function knownClasses(): Set<any> {
  return run.classes;
}

export function currentGraph(): LoadedGraph {
  if (run.graph === null) throw new Error("no graph is active: load the package first");
  return run.graph;
}

/** Sets the graph and the project that the objects of this run see. */
export function activate(graph: LoadedGraph, project: Project): void {
  run.graph = graph;
  run.project = project;
}

export function runnerCommand(): string {
  return run.project ? run.project.command : "node knowledge/main.ts";
}

/** One evaluation of the project: its graph and settings apply and each scan of the files is made once. */
export async function evaluating<T>(graph: LoadedGraph, project: Project, body: () => Promise<T>): Promise<T> {
  const previous = { graph: run.graph, project: run.project, cache: run.cache };
  Object.assign(run, { graph, project, cache: new Map() });
  try {
    return await body();
  } finally {
    Object.assign(run, previous);
  }
}

/** Scans made inside are made once: by the evaluation under way, or else for this block alone. */
export function caching<T>(body: () => T): T {
  const previous = run.cache;
  run.cache = previous ?? new Map();
  try {
    return body();
  } finally {
    run.cache = previous;
  }
}

/** `scan()`, computed once per evaluation under `key`. */
export function scanned<T>(key: unknown, scan: () => T): T {
  if (run.cache === null) return scan();
  if (!run.cache.has(key)) run.cache.set(key, scan());
  return run.cache.get(key) as T;
}
