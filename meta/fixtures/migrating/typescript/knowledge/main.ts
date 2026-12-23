import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Shop", budget: 2000 });

await main(project);
