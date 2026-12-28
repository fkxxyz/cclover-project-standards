import { Module, field } from "./_meta/index.ts";

export class Part extends Module.with({ paths: field<readonly string[]>([]) }) {
  override check(): string[] {
    return [];
  }

  override owns(path: string): number {
    return Math.max(
      0,
      ...this.paths.filter((p) => path === p || path.startsWith(p + "/")).map((p) => p.length),
    );
  }
}
