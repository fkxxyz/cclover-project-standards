import { Term, field } from "./_meta/index.ts";

export class Alias extends Term.with({ check: field<string>() } as any) {}
