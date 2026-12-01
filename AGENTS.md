# Agent Guidelines for the RocketQ Agent Skill

Rules for anyone (human or agent) changing this repository.

## Scope

The skill covers three jobs: integrating the RocketQ Swift SDK, building an email sign-up form in an iOS app, and operating RocketQ through its MCP server. Content that does not serve one of them does not belong here.

- `references/signup-form-ios.md` is vendor-neutral. RocketQ appears only in its last section.
- `references/integrate-sdk.md` and `references/mcp-tools.md` are RocketQ-specific.
- `SKILL.md` stays short and operational: rules, workflows, router, checklist. Depth goes in references.

## Hard rules

1. **No secrets.** No keys, tokens, passwords, webhook secrets. Example values are obviously fake placeholders, in the skill and in evals.
2. **No hard-coded key, package URL or version** in the skill. The prompt that installs the skill supplies the app name, public key, package URL and version. Use placeholders such as `<PUBLIC_KEY_FROM_THE_PROMPT>`.
3. **No real app names.** Do not name any customer's or the author's app anywhere: skill, references, evals, README, commits. Use generic wording or an obviously invented name in evals.
4. **No internal infrastructure.** No hosting provider names, cloud account ids, database or bucket names, internal repository paths, internal file names, or deployment details. Describe behaviour as the user sees it.
5. **No learned numbers.** Do not publish tuned limits, thresholds or statistics measured from RocketQ's network or customers. Describe the rule, not the number. Numbers that are part of a public API contract (for example a documented minimum) are fine when the tool schema states them.
6. **Source of truth for tools and steps.** `references/mcp-tools.md` follows the RocketQ MCP server's tool list and instructions. `references/integrate-sdk.md` follows the setup prompt that RocketQ shows during onboarding. When either changes, update the reference and bump the version.

## Content guidelines

- Plain, concrete prose. No filler, no hype, no marketing language.
- "Always" and "never" only for correctness and safety (confirmation, secrets, stop rules). Use "consider" or "prefer" for taste.
- Every Apple API claim in `signup-form-ios.md` is marked **Verified** (checked against Apple's documentation) or **Unverified**. Check the page before changing a claim, and keep the "Not verified" list current.
- Mark deprecation and minimum OS versions only when you checked them.
- Code samples compile in principle: real API names, complete enough to paste. No pseudocode unless labelled.
- Tool names in `mcp-tools.md` match the server exactly. Do not describe a tool that does not exist.
- Safety rules in `SKILL.md` and `mcp-tools.md` must stay in sync: preview before confirm, no unprompted enabling, new versions instead of editing published ones, `plan_experiment` before tests, stop when there is no email form.

## Evals

`evals/evals.json` must keep a case for each safety rule: refuse to enable unprompted, plan before testing, the five text-field modifiers, and stopping when there is no form. When you add or change a safety rule, add or update an eval in the same change.

## Versioning

Manifests and `CHANGELOG.md` carry the version. The Release workflow bumps the manifests; update `CHANGELOG.md` before running it.
