/** Field declarations: 100% erasable syntax, so a class's parameters and their types survive type stripping. */

export interface FieldSpec<T, Optional extends boolean> {
  readonly __field: true;
  readonly optional: Optional;
  readonly defaultValue: T | (() => T) | undefined;
  readonly isFactory: boolean;
}

export function field<T>(): FieldSpec<T, false>;
export function field<T>(defaultValue: T): FieldSpec<T, true>;
export function field<T>(...args: [] | [T]): FieldSpec<T, boolean> {
  return {
    __field: true,
    optional: args.length > 0,
    defaultValue: args[0],
    isFactory: false,
  };
}

export function fieldFactory<T>(factory: () => T): FieldSpec<T, true> {
  return {
    __field: true,
    optional: true,
    defaultValue: factory,
    isFactory: true,
  };
}

export type SchemaRecord = Record<string, FieldSpec<any, boolean>>;

type RequiredKeys<S extends SchemaRecord> = {
  [K in keyof S]: S[K] extends FieldSpec<any, false> ? K : never;
}[keyof S];

type OptionalKeys<S extends SchemaRecord> = {
  [K in keyof S]: S[K] extends FieldSpec<any, true> ? K : never;
}[keyof S];

type FieldType<F> = F extends FieldSpec<infer T, any> ? T : never;

export type Simplify<T> = { [K in keyof T]: T[K] } & {};

export type InferInit<S extends SchemaRecord> = Simplify<
  { [K in RequiredKeys<S>]: FieldType<S[K]> } &
    { [K in OptionalKeys<S>]?: FieldType<S[K]> }
>;

/** The optional fields, as an element's last argument. */
export type Options<S extends SchemaRecord> = { [K in OptionalKeys<S>]?: FieldType<S[K]> };

export type InferProps<S extends SchemaRecord> = Simplify<{
  readonly [K in keyof S]: FieldType<S[K]>;
}>;

export function schemaOf(cls: Function): SchemaRecord {
  const chain: Function[] = [];
  let cur: unknown = cls;
  while (cur && cur !== Function.prototype) {
    if (Object.prototype.hasOwnProperty.call(cur, "ownSchema")) {
      chain.unshift(cur as Function);
    }
    cur = Object.getPrototypeOf(cur);
  }
  const merged: SchemaRecord = {};
  for (const c of chain) {
    Object.assign(merged, (c as unknown as { ownSchema: SchemaRecord }).ownSchema);
  }
  return merged;
}
