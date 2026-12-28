/** The object model: relations between objects, the base classes, and what one string may hold. */

import { field, schemaOf, type InferInit, type InferProps, type SchemaRecord, type Simplify } from "./fields.ts";
import { normRel, safeRealpath } from "./files.ts";
import { type MiniCallSite, urlMod } from "./node.ts";
import { created, currentGraph, isMeta, knownClasses } from "./runtime.ts";

export const LIMIT = 240;
const BREAK_RE = /[.!?]["')\]`*]*\s+[A-Z"'(`*]/;

export const Relation = Object.freeze({
  COMPOSITION: Object.freeze({ name: "COMPOSITION", value: "composition" }),
  USE: Object.freeze({ name: "USE", value: "use" }),
  SATISFY: Object.freeze({ name: "SATISFY", value: "satisfy" }),
  VERIFY: Object.freeze({ name: "VERIFY", value: "verify" }),
  APPLIES_TO: Object.freeze({ name: "APPLIES_TO", value: "applies to" }),
  REFINE: Object.freeze({ name: "REFINE", value: "refine" }), // one dimension of a broader requirement: SysML «refine»
  RESTS_ON: Object.freeze({ name: "RESTS_ON", value: "rests on" }),
  TRACE: Object.freeze({ name: "TRACE", value: "trace" }),
} as const);
export type Relation = (typeof Relation)[keyof typeof Relation];

export const { COMPOSITION, USE, SATISFY, VERIFY, APPLIES_TO, REFINE, RESTS_ON, TRACE } = Relation;

export function relationsOf(cls: Function): Record<string, Relation> {
  const chain: Function[] = [];
  let cur: unknown = cls;
  while (cur && cur !== Function.prototype) {
    if (Object.prototype.hasOwnProperty.call(cur, "relations")) {
      chain.unshift(cur as Function);
    }
    cur = Object.getPrototypeOf(cur);
  }
  const merged: Record<string, Relation> = {};
  for (const c of chain) {
    const rels = (c as unknown as { relations?: Record<string, Relation> }).relations;
    if (rels) Object.assign(merged, rels);
  }
  return merged;
}

export type Ref<T> = T | (() => T);
export type OneOrMany<T> = T | readonly T[];
export type Names = ReadonlyMap<KnowledgeObject, string>;

/** What renders one run of a section's items. */
export interface RunKind {
  renderRun(run: readonly unknown[], whole: KnowledgeObject): string[];
}

/** A member of an enumeration a field holds, shown by its name. */
export class Kind {
  readonly name: string;
  readonly value: string;

  constructor(name: string, value: string) {
    this.name = name;
    this.value = value;
    Object.freeze(this);
  }
}

export function abstractMethodsOf(cls: Function): string[] {
  const needed = new Set<string>();
  const chain: Function[] = [];
  let cur: unknown = cls;
  while (cur && cur !== Function.prototype) {
    chain.unshift(cur as Function);
    cur = Object.getPrototypeOf(cur);
  }
  for (const c of chain) {
    const own = Object.prototype.hasOwnProperty.call(c, "abstractMethods");
    for (const m of own ? (c as unknown as { abstractMethods: readonly string[] }).abstractMethods : []) {
      needed.add(m);
    }
    for (const m of [...needed]) {
      const proto = (c as { prototype?: Record<string, unknown> }).prototype;
      if (proto && Object.prototype.hasOwnProperty.call(proto, m)) {
        needed.delete(m);
      }
    }
  }
  return [...needed];
}

function captureCallerFile(): string {
  const errCtor = Error as unknown as {
    prepareStackTrace?: (err: Error, stack: MiniCallSite[]) => unknown;
  };
  const prev = errCtor.prepareStackTrace;
  let frames: MiniCallSite[] = [];
  try {
    errCtor.prepareStackTrace = (_err: Error, stack: MiniCallSite[]) => stack;
    const err = new Error();
    frames = err.stack as unknown as MiniCallSite[];
  } finally {
    errCtor.prepareStackTrace = prev;
  }
  let lastCtorIdx = -1;
  for (let i = 0; i < frames.length; i++) {
    const fn = frames[i]?.getFileName();
    if (!fn) continue;
    const raw = fn.startsWith("file://") ? urlMod.fileURLToPath(fn) : fn;
    const resolved = safeRealpath(raw);
    if (isMeta(resolved) || frames[i]!.isConstructor()) {
      lastCtorIdx = i;
    } else if (lastCtorIdx !== -1) {
      return resolved;
    }
  }
  return "";
}

interface BaseInit {
  summary: string;
  text?: string | readonly string[];
}

export abstract class KnowledgeObject {
  static question = "";
  static chapter: readonly number[] = [];
  static full = false;
  static collect = false;
  static acyclic = false;
  static reasoned = "";
  static grounded = false; // its reasons must lead, reason by reason, to a confirmed requirement
  static anywhere = false;
  static cascades = true; // whether it lists as a rule of its module rather than a counted object
  static relations: Record<string, Relation> = {};
  static abstractMethods: readonly string[] = [];
  static ownSchema: SchemaRecord = {
    summary: field<string>(),
    text: field<string | readonly string[]>([]),
  };

  readonly summary!: string;
  readonly text!: string | readonly string[];
  private _homeFile: string;
  private readonly _order: number;
  private _carried = false;

  constructor(init: BaseInit) {
    const cls = new.target;
    registerClassChain(cls);
    const missingAbstract = abstractMethodsOf(cls);
    if (missingAbstract.length > 0) {
      throw new TypeError(
        `Can't instantiate abstract class ${cls.name} without an implementation for abstract method '${missingAbstract[0]}'`,
      );
    }
    if (!init || typeof init !== "object") {
      throw new TypeError(`${cls.name} expects an initialization object`);
    }
    const schema = schemaOf(cls);
    const rawInit = init as unknown as Record<string, unknown>;
    const selfRec = this as unknown as Record<string, unknown>;
    for (const key of Object.keys(rawInit)) {
      if (!Object.hasOwn(schema, key)) throw new TypeError(`${cls.name} got an unexpected property: '${key}'`);
    }
    for (const [key, spec] of Object.entries(schema)) {
      const val = rawInit[key];
      if (val === undefined) {
        if (!spec.optional) {
          throw new TypeError(`${cls.name} missing 1 required property: '${key}'`);
        }
        selfRec[key] = spec.isFactory ? (spec.defaultValue as () => unknown)() : spec.defaultValue;
      } else {
        selfRec[key] = val;
      }
    }
    this._homeFile = captureCallerFile();
    this._order = created().length;
    created().push(this);
    // only the class itself names the need it protects: a project's subclass is a rule of its own and gives its reason
    if (Object.hasOwn(cls, "own_need") && !many(selfRec[cls.reasoned]).length) {
      selfRec[cls.reasoned] = [(cls as unknown as { own_need: KnowledgeObject }).own_need];
    }
  }

  /** Marks an object the meta-code carries into every project, made in `file`. */
  carriedBy(file: string): this {
    this._homeFile = file;
    this._carried = true;
    return this;
  }

  isCarried(): boolean {
    return this._carried;
  }

  /** The file that created the object. */
  definedIn(): string {
    return this._homeFile;
  }

  creationOrder(): number {
    return this._order;
  }

  check(): readonly string[] | Promise<readonly string[]> {
    return [];
  }

  warn(): readonly string[] | Promise<readonly string[]> {
    return [];
  }

  tag(): string {
    return "";
  }

  binding(): readonly string[] {
    return [];
  }

  entry(): readonly string[] {
    const why = (this as { why?: unknown }).why;
    return [
      this.summary,
      ...this.binding(),
      ...(typeof why === "string" && why.trim() ? [`why: ${why}`] : []),
    ];
  }

  /** The pillar of governance this object belongs to, or null when it governs nothing. */
  governanceKind(): Kind | null {
    return null;
  }

  /** The object as `show` prints it inside a field of another. */
  reference(names: Names): string {
    const name = names.get(this);
    return name ? `${name}: ${this.summary}` : this.summary;
  }

  /** The object as a guide or page cites it, `whole` being the one that cites. */
  cite(_whole: KnowledgeObject): string {
    return `\`${currentGraph().nameOf.get(this)}\``;
  }

  /** What renders this object among a section's items: consecutive items of one kind form one block. */
  runKind(): Partial<RunKind> {
    return this.constructor as unknown as Partial<RunKind>;
  }

  /** The project paths this object accounts for as documents; one ending in `/` covers all below it. */
  coveredPaths(): readonly string[] {
    return [];
  }

  /** [how it names them, the project files this object is why they count as used]: the tests it names. */
  entryFiles(): [string, readonly string[]] {
    return ["a test of", testsOf(this).map((t) => normRel(t.split("::")[0]!))];
  }

  /** [field, value] of each value the object prints as a sentence where a guide or page holds it. */
  said(): Array<[string, unknown]> {
    return [];
  }

  prose(): string[] {
    return typeof this.text === "string" ? [this.text] : [...this.text];
  }

  static with<
    TBase extends abstract new (init: any) => KnowledgeObject,
    S extends SchemaRecord,
  >(
    this: TBase,
    ownSchema: S,
    options?: {
      relations?: Partial<Record<keyof S & string, Relation>>;
    },
  ): (abstract new (
    init: Simplify<ConstructorParameters<TBase>[0] & InferInit<S>>,
  ) => InstanceType<TBase> & InferProps<S>) &
    Omit<TBase, "prototype"> {
    const Base = this as unknown as typeof KnowledgeObject;
    for (const key of Object.keys(ownSchema)) {
      for (let cur: any = Base; cur?.prototype; cur = Object.getPrototypeOf(cur)) {
        if (key !== "constructor" && typeof Object.getOwnPropertyDescriptor(cur.prototype, key)?.value === "function") {
          throw new TypeError(`field \`${key}\` hides the method ${cur.name}.${key}(); rename the field`);
        }
      }
    }
    abstract class Extended extends (Base as any) {
      static _synthetic = true;
      static ownSchema = ownSchema;
      static relations = options?.relations ? { ...options.relations } : {};
    }
    return Extended as any;
  }
}

export function registerClassChain(cls: Function): void {
  let cur: unknown = cls;
  while (typeof cur === "function" && (cur === KnowledgeObject || cur.prototype instanceof KnowledgeObject)) {
    if (cur !== KnowledgeObject && !Object.prototype.hasOwnProperty.call(cur, "_synthetic")) {
      knownClasses().add(cur);
    }
    cur = Object.getPrototypeOf(cur);
  }
}

/** Lists a class among the classes in effect before any object of it exists. */
export function registerClass(cls: Function): void {
  knownClasses().add(cls);
}

export function classes(): Array<typeof KnowledgeObject> {
  return [...knownClasses()];
}

/** Every object of the package being run, for a Rule's check. */
export function objects(): KnowledgeObject[] {
  return [...currentGraph().objs];
}

export abstract class CodeObject extends KnowledgeObject {
  static override abstractMethods: readonly string[] = ["check"];
  abstract override check(): readonly string[] | Promise<readonly string[]>;
}
registerClass(CodeObject);

export function resolve<T>(value: T | (() => T)): T;
export function resolve(value: unknown): unknown {
  return typeof value === "function" &&
    value !== KnowledgeObject &&
    !(value.prototype instanceof KnowledgeObject) &&
    !(value as { isElement?: boolean }).isElement
    ? (value as () => unknown)()
    : value;
}

export function many<T>(value: OneOrMany<T> | null | undefined): T[] {
  if (value === undefined) return [];
  return Array.isArray(value) ? [...value] : [value as T];
}

export function say(reason: unknown): string {
  const r = resolve(reason);
  return typeof r === "string" ? r : (r as KnowledgeObject).summary;
}

/** The tests an object names: it carries tests when its class declares a `tests` field. */
export function testsOf(obj: KnowledgeObject): readonly string[] {
  return "tests" in schemaOf(obj.constructor) ? (obj as unknown as { tests: readonly string[] }).tests : [];
}

/** Why a string is not one sentence short enough to hold, or null. */
export function sentenceProblem(text: string): string | null {
  const codePoints = [...text].length;
  if (text.includes("\n")) return "holds a line break; make it a tuple of sentences";
  if (codePoints > LIMIT) return `${codePoints} characters, over ${LIMIT}; say less, or make it a tuple of sentences`;
  if (BREAK_RE.test(text)) return "holds more than one sentence; make it a tuple of sentences";
  return null;
}
