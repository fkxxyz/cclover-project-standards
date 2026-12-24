import { Code, Guide, Point, Section } from "./_meta/index.ts";
import * as modules from "./modules.ts";
import { busy, count } from "./needs.ts";

export const stocking = new Guide({ summary: "How to count stock.", title: "Stocking", when: busy, serves: [count] });
export const counting = new Section({
  of: stocking,
  summary: "Counting",
  items: [
    modules.listed,
    () => modules.paged,
    new Code("bash", ["git status", "bin/shop list --json top", "bin/shop count all"]),
    new Point("Drop a shelf with `bin/shop delete <shelf>`.", { see: modules.removed }),
    new Point("Never add with `bin/shop list --all`."),
    new Point("Check with `python -m knowledge check --strict` or `python3 -m knowledge rendr`."),
    new Point("Read `python -m knowledge guide <name>`, `bin/shop add`, `bin/shop`, `bin/shop ...` or `python -m tool …` first."),
    modules.added,
    modules.absent,
  ],
});
export const others = new Section({
  of: stocking,
  summary: "Elsewhere",
  items: [modules.build, modules.sync, modules.job, modules.rewrite, modules.install, modules.stats, new Code("bash", ["npm install", "npm run tset", "git status", "git filter-branch --all", "python -m pip freeze", "python -m tool gone", "node bin/job.js gone", "bin/shop list top | grep --color a", "bin/shop list top && echo --done", "bin/shop list top; rm --force a", "bin/shop list top  # --old", "cd bin && bin/shop gone", "python -m knowledge case apple --wide"])],
});
