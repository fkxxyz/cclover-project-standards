import { Project, main } from "./_meta.ts";

export const project = new Project({ name: "Import", budget: 100 });

await main(project);
