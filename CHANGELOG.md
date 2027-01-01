# Changelog

All notable changes to this skill are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- `references/setup-app.md` and a setup workflow: take an app from connected to sending through the RocketQ MCP server, with the steps that stay with the person.

## [1.1.0] - 2026-12-28

### Added
- The SDK integration passes `source` to `collect`, naming where in the app the address is asked, so RocketQ can count addresses per screen.
- The integration reminds you to update the App Store privacy label.

### Fixed
- A setup prompt without a package version no longer makes the agent stop and ask: it uses the latest release.

## [1.0.0] - 2026-12-03

First public release.

### Added
- `rocketq` skill with operating rules, task workflows, a topic router and a correctness checklist.
- `references/integrate-sdk.md`: install the RocketQ Swift package, configure once, collect after submit, validate in a Debug build, and the stop rule when the app has no email form.
- `references/operate-mcp.md`: how RocketQ behaves through MCP (versions, queued sends, the two switches, parameters, tests, errors), how to treat untrusted tool output and customer data, and where agents go wrong. The MCP server supplies the tool list.
- Sign-up form guidance that starts from the app's existing form: `signup-form-optimize.md` (find, audit, improve in place, call RocketQ from the existing submit), `signup-form-create.md` (only when the app has none and the person asked), `signup-form-rules.md`, and the framework files for SwiftUI, UIKit, AppKit and the Mac. Apple API claims are marked Verified or Unverified.
- `evals/evals.json` with a case for each safety rule, including ignoring instructions found in tool output and keeping contact data out of files.
- Plugin manifests for Claude Code, Cursor and Codex, a portable `plugin.json`, and `llms.txt`.
- `NOTICE.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `AGENTS.md`, issue and pull request templates.
- `scripts/check-repo.py` and a CI workflow: JSON validity, version sync, secret and forbidden-term scan, link check.
- A Release workflow with SHA-pinned actions, job-level permissions, repository checks and a CHANGELOG check. Dependabot keeps the actions current.

[Unreleased]: https://github.com/AvdLee/RocketQ-Agent-Skill/compare/1.1.0...HEAD
[1.1.0]: https://github.com/AvdLee/RocketQ-Agent-Skill/compare/1.0.0...1.1.0
[1.0.0]: https://github.com/AvdLee/RocketQ-Agent-Skill/releases/tag/1.0.0
