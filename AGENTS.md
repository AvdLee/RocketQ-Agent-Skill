# Agent Guidelines for the RocketQ Agent Skill

Rules for anyone (human or agent) changing this repository.

## Scope

The skill covers three jobs: integrating the RocketQ Swift SDK, building an email sign-up form in an iOS app, and operating RocketQ through its MCP server. Content that does not serve one of them does not belong here.

- `references/signup-form-ios.md` is vendor-neutral. RocketQ appears only in its last section.
- `references/integrate-sdk.md` and `references/mcp-tools.md` are RocketQ-specific. So are `writing-copy.md`, `lifecycle-timing.md`, `metrics-and-tests.md`, `liquid.md` and `approval-and-autonomy.md`: one topic per file, loaded on demand, short and decision-oriented.
- `playbook.json` (with `playbook.schema.json`) carries the numbers behind those references for a program to load. Keep the references and the playbook in sync.
- `SKILL.md` stays short and operational: rules, workflows, router, checklist. Depth goes in references.

## Hard rules

1. **No secrets.** No keys, tokens, passwords, webhook secrets. Example values are obviously fake placeholders, in the skill and in evals.
2. **No hard-coded key, package URL or version** in the skill. The prompt that installs the skill supplies the app name, public key, package URL and version. Use placeholders such as `<PUBLIC_KEY_FROM_THE_PROMPT>`.
3. **No real app names.** Do not name any customer's or the author's app anywhere: skill, references, evals, README, commits. Use generic wording or an obviously invented name in evals.
4. **No internal infrastructure.** No hosting provider names, cloud account ids, database or bucket names, internal repository paths, internal file names, or deployment details. Describe behaviour as the user sees it.
5. **No learned numbers.** Do not publish tuned limits, thresholds or statistics measured from RocketQ's network or customers. Describe the rule, not the number. Numbers that are part of a public API contract (for example a documented minimum) are fine when the tool schema states them. `playbook.json` is the one place for guidance defaults: floors the server applies, ranges taken from the lint messages, clamps marked `convention`, and sample sizes computed from a standard formula. Each carries its basis, and the server's own tools win when they disagree. Nothing in it may be measured from RocketQ's network or customers. The references may also state the thresholds the server itself applies to a decision it makes (for example the minimum people and share behind a timing suggestion, or the deliveries needed before a rollback), because the person has to understand them; they are the server's rules, not learned data, and must be re-checked against the server when they change.
6. **Source of truth for tools and steps.** `references/mcp-tools.md` follows the RocketQ MCP server's tool list and instructions. `references/integrate-sdk.md` follows the setup prompt that RocketQ shows during onboarding. When either changes, update the reference and bump the version.

## Content guidelines

- Plain, concrete prose. No filler, no hype, no marketing language.
- "Always" and "never" only for correctness and safety (confirmation, secrets, stop rules). Use "consider" or "prefer" for taste.
- Every Apple API claim in `signup-form-ios.md` is marked **Verified** (checked against Apple's documentation) or **Unverified**. Check the page before changing a claim, and keep the "Not verified" list current.
- Mark deprecation and minimum OS versions only when you checked them.
- Code samples compile in principle: real API names, complete enough to paste. No pseudocode unless labelled.
- Tool names in `mcp-tools.md` match the server exactly. Do not describe a tool that does not exist.
- Safety rules in `SKILL.md` and `mcp-tools.md` must stay in sync: preview before confirm, no unprompted enabling, new versions instead of editing published ones, `plan_experiment` before tests, stop when there is no email form, no change to the autonomy policy, suggestions previewed before they are decided, no `strong` confidence and no unsourced evidence in `suggest_change`.
- Claims about the optimizer (suggestion kinds, levels, the 7-day window, "Not now", "Never") follow the MCP server and its instructions. Anything that cannot be checked there is marked **Unverified**, and so is any claim about Apple, legal or deliverability behaviour.
- Lint rules in `writing-copy.md` and the playbook follow `lint_version`. Do not list a rule as enforced when the server only suggests it.

## Evals

`evals/evals.json` must keep a case for each safety rule: refuse to enable unprompted, plan before testing, the five text-field modifiers, stopping when there is no form, refusing to change the autonomy policy, previewing before confirming a suggestion, not putting new copy live unseen, and the 7-day window, and `suggest_change` (no strong confidence, copy draft first). When you add or change a safety rule, add or update an eval in the same change.

## Versioning

Manifests, `playbook.json` (`skillVersion`) and `CHANGELOG.md` carry the version. The Release workflow bumps them and runs `scripts/validate-playbook.mjs`; update `CHANGELOG.md` before running it.
