# Changelog

All notable changes to this skill are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.0] - Unreleased

The operating side of the skill.

### Added
- `references/mcp-tools.md` and `SKILL.md`: the suggestion tools `list_suggestions`, `get_policy`, `decide_suggestion`, `undo_suggestion` and `suggest_change`. Suggestion kinds (timing, subject, copy, new email), the three autonomy levels (Suggest by default, Auto-apply safe changes, Autopilot), the rule that no tool changes the policy, preview before `confirm`, the 7-day window in which a person's or agent's own change holds back automatic changes, "Not now" (90 days) and "Never suggest this" (until a person allows it).
- New references, one topic per file: `writing-copy.md`, `lifecycle-timing.md`, `metrics-and-tests.md`, `liquid.md`, `approval-and-autonomy.md`. Each is listed in the SKILL.md topic router, the README and `llms.txt`.
- `playbook.json` with a JSON schema: timing limits per flow step, subject and preview-text guidance, minimum test sizes and the lint rules, as guidance defaults for a program to load.
- `scripts/validate-playbook.mjs` (node, no dependencies): validates the playbook against its schema, checks its numbers and that every manifest has the same version, and scans the skill text for terms that must not appear. It runs in the Release workflow.
- `suggest_change`: an agent writes subject, timing, copy or new-email suggestions into the person's Inbox. It applies nothing itself, and a suggestion an agent writes always waits for a person at every autonomy level; only the optimizer's own suggestions can apply themselves. Evidence rows need a source, confidence is `early` or `moderate` (never `strong`, which is the optimizer's own measurement), copy needs a draft created with `create_version` first, there is one open suggestion per email and kind, and anything the person held back is refused.
- What the optimizer now does, verified against the server: timing suggestions from the app's own converted people (at least 30, at least 40% reaching the goal before the email; win-back flows excluded); a running test's clear winner goes live by itself only on Auto-apply or Autopilot above the person's bar when nobody changed the email after the test began, otherwise the person uses "Put winner live" (not covered by `decide_suggestion`; whether an MCP route exists is marked Unverified); automatic rollback of a change that applied itself when unsubscribes pass the person's limit in 7 days with at least 100 delivered (a person's own change is never reversed); the Monday digest for the owner.
- Sixteen new evals (11 to 26): refusing to change the autonomy policy, preview before confirm, no new copy live unseen, the 7-day window, a subject within guidance, the Liquid subset, timing limits, small-volume tests, undo and holding back suggestions, no strong confidence, copy draft first, held-back refusal, no invented route for winners, accurate rollback claims and where timing suggestions come from.

### Changed
- Version 0.2.0 in all manifests. The Release workflow also bumps `playbook.json`.
- `AGENTS.md` and `CONTRIBUTING.md` describe the playbook, the new checks and the evals each safety rule needs.

## [0.1.0] - 2026-12-01

### Added
- `rocketq` skill with operating rules, task workflows, a topic router and a correctness checklist.
- `references/signup-form-ios.md`: vendor-neutral guidance for an email sign-up form in an iOS app (SwiftUI first, UIKit equivalents), with Apple API claims marked Verified or Unverified.
- `references/integrate-sdk.md`: install the RocketQ Swift package, configure once, collect after submit, validate in a Debug build, the stop rule when the app has no email form.
- `references/mcp-tools.md`: the RocketQ MCP tool map and the safe edit loop (version, lint, preview, publish with confirmation), flows and switches, parameters, and A/B tests that start with `plan_experiment`.
- `evals/evals.json` with ten cases covering the safety rules.
- Plugin manifests for Claude Code, Cursor and Codex, a portable `plugin.json`, `llms.txt`, and a Release workflow.

[Unreleased]: https://github.com/AvdLee/RocketQ-Agent-Skill/compare/0.1.0...HEAD
[0.2.0]: https://github.com/AvdLee/RocketQ-Agent-Skill/compare/0.1.0...0.2.0
[0.1.0]: https://github.com/AvdLee/RocketQ-Agent-Skill/releases/tag/0.1.0
