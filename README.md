# RocketQ Agent Skill

An [Agent Skill](https://agentskills.io/home) for [RocketQ](https://rocketq.app), which turns RevenueCat webhooks into lifecycle email (trial reminders, cancellation follow-ups, billing-issue recovery, win-back) for iOS apps.

> **This repository is private for now.** Installing it needs GitHub access to `AvdLee/RocketQ-Agent-Skill`. See [Install](#install).

The skill teaches a coding agent three jobs:

1. **Add the RocketQ Swift SDK to an iOS app**: install the package, call `RocketQ.configure` once after `Purchases.configure`, call `RocketQ.shared.collect` after the customer submits their address, and validate in a Debug build. If the app has no email form, the agent reports and stops instead of inventing one.
2. **Build or review an email sign-up form in iOS**: SwiftUI first, UIKit equivalents. Keyboard and content type, autocapitalization, focus, lenient validation, consent, double opt-in, accessibility and the App Store privacy label. This part is vendor-neutral.
3. **Operate RocketQ through its MCP server**: read performance, edit email copy through versions, preview and lint before publishing, switch emails and flows on only when asked, use parameters such as `{{ intro }}` and `{{ signature }}`, and plan an A/B test before starting one.

## What's inside

```
skills/rocketq/
  SKILL.md                      operating rules, workflows, topic router, checklist
  references/
    signup-form-ios.md          email sign-up form best practices for iOS
    integrate-sdk.md            install and wire the Swift SDK
    mcp-tools.md                MCP tool map and the safe edit loop
evals/evals.json                prompts and expectations for checking the skill
```

References load on demand, so the agent reads only the file for the task at hand.

## What the agent is told

- It never invents the app name, the public key (`rq_pub_...`), the package URL or the version. The prompt that installs the skill supplies them.
- It never enables an email or a flow unless you asked for that one.
- It never edits a published version; it makes a new one, lints and previews it, and shows you the preview before it publishes.
- It starts every test with `plan_experiment`.
- It never writes a token or secret into code, commits or messages.

## Install

The repository is private, so every method needs GitHub access that your machine can use (for example `gh auth login` or an SSH key with access to the repository). The Cursor, Codex and skills CLI paths below have not been tested against a private repository yet; if one fails, clone the repository and copy `skills/rocketq` into the tool's skills folder.

### Claude Code

```bash
/plugin marketplace add AvdLee/RocketQ-Agent-Skill
/plugin install rocketq@rocketq-agent-skill
```

Claude Code clones private marketplaces with your existing git credentials. If the clone fails, run `gh auth status`, or use the full SSH URL: `/plugin marketplace add git@github.com:AvdLee/RocketQ-Agent-Skill.git`. Background auto-update of private marketplaces needs a token in the environment (`GITHUB_TOKEN` or `GH_TOKEN`).

### Cursor

Clone the repository and place it where Cursor loads local plugins:

```bash
git clone git@github.com:AvdLee/RocketQ-Agent-Skill.git ~/.cursor/plugins/local/rocketq
```

Restart Cursor. Cursor reads the root `plugin.json` and `.cursor-plugin/plugin.json`. A private repository cannot be installed from the Cursor Marketplace.

### Codex

Clone the repository and copy or link the skill into your Codex skills folder:

```bash
git clone git@github.com:AvdLee/RocketQ-Agent-Skill.git ~/src/RocketQ-Agent-Skill
mkdir -p ~/.codex/skills
ln -s ~/src/RocketQ-Agent-Skill/skills/rocketq ~/.codex/skills/rocketq
```

Start a new Codex session. The repository also ships `.codex-plugin/plugin.json` for plugin-based installs, but a private repository is not available from the Plugins Directory.

### Any tool that supports the skills CLI

```bash
npx skills@latest add git@github.com:AvdLee/RocketQ-Agent-Skill.git --skill rocketq
```

This depends on your git access to the private repository and on the CLI accepting a git URL; if it does not, clone the repository and copy `skills/rocketq` into your tool's skills folder.

## Connecting the RocketQ MCP server

The operating part of the skill needs the RocketQ MCP server. Create a token in the RocketQ dashboard under Settings, MCP, and export it as `ROCKETQ_MCP_TOKEN` in your shell. The dashboard shows the server URL and the one-click or command-line install for Cursor, Codex and Claude Code. The token is a secret: never put it in this repository or in app code. A `read` token gets the read tools; a `write` token also gets the write tools.

## Evals

`evals/evals.json` holds prompts and the behaviours expected from the agent (for example, "turn on my trial emails" must not enable anything, and a test must start with `plan_experiment`). Run them with any skill evaluation harness that reads the `skill-creator` format.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md). Releases follow [CHANGELOG.md](CHANGELOG.md).

## License

MIT. See [LICENSE](LICENSE).
