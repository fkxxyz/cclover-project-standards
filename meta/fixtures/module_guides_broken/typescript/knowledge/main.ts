import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "ModuleGuidesBroken", command: "python -m knowledge" });

await main(project);
