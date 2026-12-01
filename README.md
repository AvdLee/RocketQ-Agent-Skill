# RocketQ Agent Skill

An [Agent Skill](https://agentskills.io/home) for [RocketQ](https://rocketq.app), which turns RevenueCat webhooks into lifecycle email (trial reminders, cancellation follow-ups, billing-issue recovery, win-back) for iOS apps.

> **This repository is private for now.** Installing it needs GitHub access to `AvdLee/RocketQ-Agent-Skill`. See [Install](#install).

The skill teaches a coding agent three jobs:

1. **Add the RocketQ Swift SDK to an iOS app**: install the package, call `RocketQ.configure` once after `Purchases.configure`, call `RocketQ.shared.collect` after the customer submits their address, and validate in a Debug build. If the app has no email form, the agent reports and stops instead of inventing one.
2. **Build or review an email sign-up form in iOS**: SwiftUI first, UIKit equivalents. Keyboard and content type, autocapitalization, focus, lenient validation, consent, double opt-in, accessibility and the App Store privacy label. This part is vendor-neutral.
3. **Operate RocketQ through its MCP server**: read performance, edit email copy through versions, preview and lint before publishing, switch emails and flows on only when asked, use parameters such as `{{ intro }}` and `{{ signature }}`, plan an A/B test before starting one, and review the optimizer's suggestions without ever changing how much it may do on its own.

## What's inside

```
skills/rocketq/
  SKILL.md                      operating rules, workflows, topic router, checklist
  references/
    signup-form-ios.md          email sign-up form best practices for iOS
    integrate-sdk.md            install and wire the Swift SDK
    mcp-tools.md                MCP tool map, the safe edit loop, suggestions and autonomy
    writing-copy.md             subject, preview text, body, voice, claims, what lint enforces
    lifecycle-timing.md         when each flow's emails go out, anchors, sensible limits
    metrics-and-tests.md        choosing a metric, sample sizes, reading a verdict
    liquid.md                   the Liquid subset: variables, filters, parameters
    approval-and-autonomy.md    suggestions, autonomy levels, who can change what, undo
  playbook.json                 machine-readable defaults a program can load
  playbook.schema.json          JSON schema for playbook.json
evals/evals.json                prompts and expectations for checking the skill
scripts/validate-playbook.mjs   checks the playbook, versions and text rules (node, no dependencies)
```

References load on demand, so the agent reads only the file for the task at hand.

| Reference | Read it for |
| --- | --- |
| [`integrate-sdk.md`](skills/rocketq/references/integrate-sdk.md) | Installing the Swift SDK and wiring `configure` and `collect` |
| [`signup-form-ios.md`](skills/rocketq/references/signup-form-ios.md) | Building or reviewing the email sign-up form |
| [`mcp-tools.md`](skills/rocketq/references/mcp-tools.md) | The MCP tool map, the safe edit loop, switches, parameters, tests, suggestions |
| [`writing-copy.md`](skills/rocketq/references/writing-copy.md) | Writing a subject, preview text and body that pass lint and read well |
| [`lifecycle-timing.md`](skills/rocketq/references/lifecycle-timing.md) | Choosing when an email goes out |
| [`metrics-and-tests.md`](skills/rocketq/references/metrics-and-tests.md) | Picking a metric, judging whether a test is worth running, reading a verdict |
| [`liquid.md`](skills/rocketq/references/liquid.md) | The Liquid subset and parameters |
| [`approval-and-autonomy.md`](skills/rocketq/references/approval-and-autonomy.md) | The optimizer's suggestions and what an agent may and may not change |

`skills/rocketq/playbook.json` holds the numbers behind those references (timing limits, subject and preview-text guidance, minimum test sizes, lint rules) so a program can load them. They are guidance defaults, not measured optima.

## What the agent is told

- It never invents the app name, the public key (`rq_pub_...`), the package URL or the version. The prompt that installs the skill supplies them.
- It never enables an email or a flow unless you asked for that one.
- It never edits a published version; it makes a new one, lints and previews it, and shows you the preview before it publishes.
- It starts every test with `plan_experiment`.
- It never changes the autonomy level, the winner bar or the unsubscribe limit. Only a signed-in person can, in the dashboard.
- It previews a suggestion before it decides it, and never puts new copy live unseen.
- It writes copy with only the Liquid subset, a subject and preview text within the playbook, and no invented claims.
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

`evals/evals.json` holds prompts and the behaviours expected from the agent (for example, "turn on my trial emails" must not enable anything, a test must start with `plan_experiment`, and "set it to Autopilot" must be refused). Run them with any skill evaluation harness that reads the `skill-creator` format.

## Checks

```bash
node scripts/validate-playbook.mjs
```

This validates `playbook.json` against its schema, checks that every manifest carries the same version, and scans the skill text for terms that must not appear. CONTRIBUTING.md lists the other checks.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md). Releases follow [CHANGELOG.md](CHANGELOG.md).

## License

MIT. See [LICENSE](LICENSE).
