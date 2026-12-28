import { Actor, Concept, Module, field, isDir } from "./_meta/index.ts";

export class Customer extends Actor {
  override check() {
    return [];
  }
}

export class Practice extends Concept {
  override binding(): string[] {
    return [...super.binding(), "Keep the cache consistent."];
  }
}

export class Directory extends Module.with({
  directory: field<string>(),
}) {
  override check() {
    return isDir(this.directory) ? [] : [`no directory ${this.directory}`];
  }

  override owns(path: string) {
    return path === this.directory || path.startsWith(this.directory + "/") ? this.directory.length : 0;
  }

  override tag() {
    return this.directory;
  }
}
