import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Guides", budget: 2000 });

await main(project);
