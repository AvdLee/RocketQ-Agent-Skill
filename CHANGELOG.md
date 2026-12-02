# Changelog

All notable changes to this skill are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed
- Sign-up form guidance no longer recommends removing an optional field (such as a first name) that an existing form already has. Improving a form never adds fields. The skill may mention that dropping the field could raise conversion, as a trade-off for the owner.

## [0.2.0] - 2026-12-02

### Added
- macOS support in the sign-up form guidance: `references/signup-form-macos.md` (sheets, Return and Escape, sandbox network entitlement, text size) and AppKit and SwiftUI-on-Mac code, with Apple API claims marked Verified or Unverified.
- GitHub funding file.
- Eval 11: an existing form is improved in place and RocketQ is called from its existing submit.

### Changed
- Sign-up form guidance now starts from the app's existing form. New `references/signup-form-optimize.md` (find, audit, minimal changes, call RocketQ from the existing submit) and `references/signup-form-create.md` (only when the app has none and the person asked, then run the same audit). The iOS checklist moved into the audit table.
- The sign-up form references are split by framework instead of by platform: `signup-form-rules.md` (rules for every platform), `signup-form-swiftui.md` (one sample for iOS and macOS), `signup-form-uikit.md`, `signup-form-appkit.md`, and `signup-form-macos.md` (Mac specifics). `signup-form-ios.md` is gone. An agent reads only the files for the app's framework.
- `references/mcp-tools.md` is now `references/operate-mcp.md`. The tool tables and step lists are gone, because the MCP server already supplies tool names, arguments and descriptions. The file keeps only behaviour the tool descriptions do not cover.
- `SKILL.md`: shorter description, one condensed checklist, and a note that tool details come from the connected server.
- README: added a "Get started" section that points to the onboarding prompt for first setup and lists example prompts for improving emails, tests and the sign-up form afterwards.
- README: removed the private-repository notice, the Evals section and the external Agent Skills link; the MCP setup is a numbered list that links to the dashboard.

## [0.1.0] - 2026-12-01

### Added
- `rocketq` skill with operating rules, task workflows, a topic router and a correctness checklist.
- `references/signup-form-ios.md`: vendor-neutral guidance for an email sign-up form in an iOS app (SwiftUI first, UIKit equivalents), with Apple API claims marked Verified or Unverified.
- `references/integrate-sdk.md`: install the RocketQ Swift package, configure once, collect after submit, validate in a Debug build, the stop rule when the app has no email form.
- `references/mcp-tools.md`: the RocketQ MCP tool map and the safe edit loop (version, lint, preview, publish with confirmation), flows and switches, parameters, and A/B tests that start with `plan_experiment`.
- `evals/evals.json` with ten cases covering the safety rules.
- Plugin manifests for Claude Code, Cursor and Codex, a portable `plugin.json`, `llms.txt`, and a Release workflow.

[Unreleased]: https://github.com/AvdLee/RocketQ-Agent-Skill/compare/0.2.0...HEAD
[0.2.0]: https://github.com/AvdLee/RocketQ-Agent-Skill/compare/v0.1.0...0.2.0
[0.1.0]: https://github.com/AvdLee/RocketQ-Agent-Skill/releases/tag/v0.1.0
