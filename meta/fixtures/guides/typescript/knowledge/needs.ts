import { Agent, Criterion, Feature, Goal, Story, User } from "./_meta/index.ts";

export const steady = new Goal({ summary: "Changes to the project are not redone" });
export const changer = new User({ summary: "A person who has the project changed" });
export const guiding = new Feature({ summary: "Guiding a change", serves: [steady] });
export const ordered = new Story({
  summary: "A change is made in order",
  of: guiding,
  user: changer,
  want: "Get a change",
  so_that: "It is done once",
});
export const followed = new Criterion({
  summary: "An agent follows the guides",
  of: ordered,
  manual: "Watch an agent make a change",
});
export const assistant = new Agent({ summary: "An assistant changing the project for them", acts_for: changer });
export const helped = new Story({ summary: "The assistant makes a change in order", of: guiding, agent: assistant, want: "Make a change", so_that: "It is done once" });
export const helped_followed = new Criterion({ summary: "The assistant keeps the order", of: helped, manual: "Watch the assistant make a change" });
export const told = new Story({ summary: "The assistant reports a change", of: guiding, agent: assistant, want: "Report a change", so_that: "It is understood once" });
export const told_read = new Criterion({ summary: "The report is read once", of: told, manual: "Read the report" });
