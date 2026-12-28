import {
  Agent,
  Concept,
  Constraint,
  Criterion,
  Decision,
  Fact,
  Feature,
  Generated,
  Goal,
  Guide,
  Module,
  Page,
  Placement,
  Problem,
  Quality,
  Rejected,
  Rule,
  Scenario,
  Situation,
  Standard,
  Story,
  Strategy,
  User,
} from "./_meta/index.ts";

export class Part extends Module {
  override check() {
    return [];
  }
}

export class Kept extends Rule {
  override check() {
    return [];
  }
}

export class Rendered extends Generated {
  render() {
    return "x\n";
  }
}

// requirements
export const lost: Problem = new Problem({ summary: "Work gets built for nobody" });
export const orphan: Problem = new Problem({ summary: "Nothing answers this problem" });
export const sells: Goal = new Goal({ summary: "Everything built is wanted", solves: [lost] });
export const dream: Goal = new Goal({ summary: "A goal nothing delivers" });
export const refined: Goal = new Goal({ summary: "A goal only a quality refines" });
export const who: User = new User({ summary: "Someone" });
export const buying: Feature = new Feature({ summary: "Buying", serves: [sells] });
export const paying: Feature = new Feature({ summary: "Paying", parent: buying });
export const empty: Feature = new Feature({ summary: "A leaf feature nobody asked for", parent: buying });
export const pay: Story = new Story({ summary: "Pay", of: paying, user: who, want: "Something", so_that: "A reason" });
export const pay_seen: Criterion = new Criterion({ summary: "The payment shows", of: pay, manual: "Look at it" });
export const unverified: Criterion = new Criterion({ summary: "Nothing verifies this", of: pay });
export const unmet: Story = new Story({ summary: "Refund, which only the feature's module answers for", of: paying, user: who, want: "Something", so_that: "A reason" });
export const unmet_seen: Criterion = new Criterion({ summary: "The refund shows", of: unmet, manual: "Look at it" });
export const maybe: Story = new Story({ summary: "A story an agent guessed", provisional: true, of: paying, user: who, want: "Something", so_that: "A reason" });
export const maybe_seen: Criterion = new Criterion({ summary: "The guess shows", provisional: true, of: maybe, manual: "Look at it" });
export const helper: Agent = new Agent({ summary: "An assistant for someone", acts_for: who });
export const guided: Story = new Story({ summary: "A guide leads the agent to it", of: paying, agent: helper, want: "Something", so_that: "A reason" });
export const guided_seen: Criterion = new Criterion({ summary: "The guided one shows", of: guided, manual: "Look at it" });
export const paged: Story = new Story({ summary: "A page leads the agent to it through a criterion", of: paying, agent: helper, want: "Something", so_that: "A reason" });
export const paged_seen: Criterion = new Criterion({ summary: "The paged one shows", of: paged, manual: "Look at it" });
export const unguided: Story = new Story({ summary: "Nothing leads the agent to it", of: paying, agent: helper, want: "Something", so_that: "A reason" });
export const unguided_seen: Criterion = new Criterion({ summary: "The unguided one shows", of: unguided, manual: "Look at it" });
export const unguided_guess: Story = new Story({ summary: "Nothing leads the agent to this guess", provisional: true, of: paying, agent: helper, want: "Something", so_that: "A reason" });
export const unguided_guess_seen: Criterion = new Criterion({ summary: "The unguided guess shows", provisional: true, of: unguided_guess, manual: "Look at it" });
export const speed: Quality = new Quality({ summary: "Answers are quick", target: "Under 1 second" });
export const broad: Quality = new Quality({ summary: "Changes are safe", target: "No surprise", refines: refined });
export const narrow: Quality = new Quality({ summary: "Names are safe", target: "No typo ships", refines: broad });
export const narrower: Quality = new Quality({ summary: "Fields are safe", target: "No bad field ships", refines: narrow });
export const unsat: Quality = new Quality({ summary: "Nobody keeps it safe at rest", target: "Encrypted" });
export const untargeted: Quality = new Quality({ summary: "Something nobody measured" });
export const fact: Fact = new Fact({ summary: "Water is wet" });

// choices grounded: directly, through a chain of decisions, through a constraint, past an unconfirmed reason, out of a cycle
export const d_story: Decision = new Decision({ summary: "Rests on a story", because: [pay], options: [] });
export const d_chain: Decision = new Decision({ summary: "Rests on a decision that rests on a story", because: [d_story], options: [] });
export const limit: Constraint = new Constraint({ summary: "A limit a story sets", because: [pay] });
export const d_limit: Decision = new Decision({ summary: "Rests on a constraint that rests on a story", because: [limit], options: [] });
export const d_criterion: Decision = new Decision({ summary: "Rests on a criterion", because: [pay_seen], options: [] });
export const d_quality: Decision = new Decision({ summary: "Rests on a quality", because: [speed], options: [] });
export const d_feature: Decision = new Decision({ summary: "Rests on a feature", because: [paying], options: [] });
export const d_mixed: Decision = new Decision({ summary: "Rests on a guess and on a story", because: [maybe, pay], options: [] });
export const exit_b: Concept = new Concept({ summary: "The cycle's way out", rule: "Follow it.", because: [pay] });
export const exit_a: Concept = new Concept({ summary: "In a cycle with a way out", rule: "Follow it.", because: [exit_b] });
exit_b.because = [exit_a, pay];

// choices that reach no confirmed requirement
export const d_goal: Decision = new Decision({ summary: "Rests on a goal alone", because: [sells], options: [] });
export const d_fact: Decision = new Decision({ summary: "Rests on a fact and a problem", because: [fact, lost], options: [] });
export const d_none: Decision = new Decision({ summary: "Gives nothing", because: [], options: [] });
export const d_guess: Decision = new Decision({ summary: "Rests on guesses alone", because: [maybe_seen, maybe], options: [] });
export const d_over_guess: Decision = new Decision({ summary: "Rests on a decision that rests on guesses", because: [d_guess], options: [] });
export const ring_a: Concept = new Concept({ summary: "One half of a ring", rule: "Follow it.", because: [] });
export const ring_b: Concept = new Concept({ summary: "The other half of a ring", rule: "Follow it.", because: [ring_a] });
ring_a.because = [ring_b];
export const strategy: Strategy = new Strategy({ summary: "A strategy for a goal alone", because: [sells] });
export const loose_limit: Constraint = new Constraint({ summary: "A constraint needs only an object", because: [sells] });
export const bare_limit: Constraint = new Constraint({ summary: "A constraint with no object", because: [] });

// modules: covered by a part, by a whole, or not at all
export const shop: Part = new Part({ summary: "Covered by its part" });
export const till: Part = new Part({ summary: "Delivers paying", parent: shop, satisfies: [pay, guided, paged, unguided, unguided_guess] });
export const drawer: Part = new Part({ summary: "Covered by its whole", parent: till });
export const shelf: Part = new Part({ summary: "A sibling nothing covers", parent: shop });
export const quick: Part = new Part({ summary: "Delivers the qualities", satisfies: [speed, narrower, paying] });
export const guess: Part = new Part({ summary: "Delivers only a guess", satisfies: [maybe] });
export const d_module: Decision = new Decision({ summary: "Rests on a module, which gives no reason onward", because: [quick], options: [] });
export const d_untargeted: Decision = new Decision({
  summary: "Rests on a quality with no target",
  because: [untargeted],
  options: [],
  why: "It was the nearest need to rest on.",
});
export const d_options: Decision = new Decision({
  summary: "A decision whose options carry no why",
  because: [pay_seen],
  options: ["A plain option", new Rejected("An empty why", "")],
  why: "It shows what an option with no why looks like.",
});
shop.because = [d_chain, d_limit, d_criterion, d_quality, d_feature, d_mixed, exit_a, d_goal, d_fact, d_none, d_over_guess, ring_a, strategy, loose_limit, bare_limit, d_module, d_untargeted, d_options];

// the other grounded classes
export const s_pay: Scenario = new Scenario({ summary: "Paying runs", involves: [shop], serves: [pay_seen] });
export const s_none: Scenario = new Scenario({ summary: "A scenario that serves nothing", involves: [shop] });
export const s_goal: Scenario = new Scenario({ summary: "A scenario that serves a goal", involves: [shop], serves: [sells] });
export const moment: Situation = new Situation({ summary: "Someone comes to the product" });
export const g_pay: Guide = new Guide({ summary: "A guide someone needs", title: "Needed", when: moment, serves: [pay] });
export const g_when: Guide = new Guide({ summary: "A guide nobody knows when to read", title: "Unread", when: "Always.", serves: [pay] });
export const g_none: Guide = new Guide({ summary: "A guide nobody needs", title: "Unneeded", when: moment, why: ["It seemed useful."] });
export const g_helper: Guide = new Guide({ summary: "A guide the helper needs", title: "Helping", when: moment, serves: [guided] });
export const entry: Page = new Page({ summary: "An entry the helper is given", title: "Entry", path: "entry.txt", when: moment, serves: [paged_seen] });
export const std: Standard = new Standard({ summary: "A standard for a fact alone", rule: "Keep it.", because: [fact] });
export const place: Placement = new Placement({ summary: "A placement for a fact alone", path: "nowhere", optional: true, because: [fact] });
export const kept: Kept = new Kept({ summary: "A rule someone needs", because: [d_story] });
export const unkept: Kept = new Kept({ summary: "A rule nobody needs" });
export const rendered: Rendered = new Rendered({ summary: "A rendered file with no object to say when", path: "out.txt", when: "Always." });
