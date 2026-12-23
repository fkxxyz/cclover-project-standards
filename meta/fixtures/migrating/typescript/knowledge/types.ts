import { Actor, Module, field, isDir } from "./_meta/index.ts";

export class Customer extends Actor {
  override check() {
    return [];
  }
}

export class Directory extends Module.with({
  directory: field<string>(),
}) {
  override check() {
    return isDir(this.directory) ? [] : [`no directory ${this.directory}`];
  }
}
