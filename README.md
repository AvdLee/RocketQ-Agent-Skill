# RocketQ Agent Skill

An Agent Skill for [RocketQ](https://rocketq.app), which turns RevenueCat webhooks into lifecycle email (trial reminders, cancellation follow-ups, billing-issue recovery, win-back) for iOS apps.

The skill teaches a coding agent three jobs:

1. **Add the RocketQ Swift SDK to an iOS app**  
   Install the package, call `RocketQ.configure` once after `Purchases.configure`, call `RocketQ.shared.collect` after the customer submits their address, and validate in a Debug build. If the app has no email form, the agent reports and stops instead of inventing one.
2. **Improve or build an email sign-up form on iOS and macOS**  
   The agent looks for the app's existing form first and improves it in place; it builds a new one only when you ask. SwiftUI first, UIKit and AppKit equivalents. Keyboard and content type, autocapitalization, focus, lenient validation, consent, double opt-in, accessibility and the App Store privacy label. This part is vendor-neutral.
3. **Operate RocketQ through its MCP server**  
   Read performance, edit email copy through versions, preview and lint before publishing, switch emails and flows on only when asked, use parameters such as `{{ intro }}` and `{{ signature }}`, and plan an A/B test before starting one.

## Get started

**First setup.** RocketQ onboarding gives you a prompt for the first setup. It contains your app name, public key, package URL and version, so the agent can add the SDK without guessing any of them. Paste that prompt into your coding agent once the skill is installed.

**After onboarding.** Use prompts like these to keep improving what you send. The ones about emails and performance need the [RocketQ MCP server](#connecting-the-rocketq-mcp-server). Replace `<app name>` with your app.

- `Use the RocketQ agent skill to analyze the emails I'm currently sending for <app name> and tell me what to improve.`
- `Use the RocketQ agent skill to check how my emails for <app name> performed over the last 30 days. Is there enough data to conclude anything?`
- `Use the RocketQ agent skill to rewrite the trial reminder email for <app name> as a new draft, show me the preview and the diff, and don't publish it yet.`
- `Use the RocketQ agent skill to plan an A/B test for the subject line of my cancellation follow-up email for <app name>. Tell me if there is enough volume to run it.`
- `Use the RocketQ agent skill to review the email sign-up form in my app and tell me how to improve it.`

The agent shows a preview and asks for your approval before it publishes a change, switches an email or flow on, or starts a test.

## What's inside

```text
skills/rocketq/
  SKILL.md                      operating rules, workflows, topic router, checklist
  references/
    signup-form-optimize.md     find and improve an existing email form, call RocketQ from it
    signup-form-create.md       build a new email form when the app has none and you ask for one
    signup-form-rules.md        rules for every platform: timing, validation, consent, privacy label
    signup-form-swiftui.md      form code for SwiftUI (iOS and macOS)
    signup-form-uikit.md        form code for UIKit
    signup-form-appkit.md       form code for AppKit
    signup-form-macos.md        what is specific to the Mac
    integrate-sdk.md            install and wire the Swift SDK
    operate-mcp.md              how RocketQ behaves through MCP, and where agents go wrong
```

References load on demand, so the agent reads only the file for the task at hand.

## Install

If a method below does not work in your tool, clone the repository and copy `skills/rocketq` into the tool's skills folder.

### Claude Code

```bash
/plugin marketplace add AvdLee/RocketQ-Agent-Skill
/plugin install rocketq@rocketq-agent-skill
```

### Cursor

Clone the repository and place it where Cursor loads local plugins:

```bash
git clone https://github.com/AvdLee/RocketQ-Agent-Skill.git ~/.cursor/plugins/local/rocketq
```

Restart Cursor. Cursor reads the root `plugin.json` and `.cursor-plugin/plugin.json`. The local plugin folder is not verified against Cursor's documentation; if it does not load, copy `skills/rocketq` into the folder Cursor loads skills from.

### Codex

Clone the repository and copy or link the skill into your Codex skills folder:

```bash
git clone https://github.com/AvdLee/RocketQ-Agent-Skill.git ~/src/RocketQ-Agent-Skill
mkdir -p ~/.codex/skills
ln -s ~/src/RocketQ-Agent-Skill/skills/rocketq ~/.codex/skills/rocketq
```

Start a new Codex session. The repository also ships `.codex-plugin/plugin.json` for plugin-based installs.

### Any tool that supports the skills CLI

```bash
npx skills@latest add https://github.com/AvdLee/RocketQ-Agent-Skill.git --skill rocketq
```

`skills@latest` downloads and runs the newest version of a third-party tool. Pin a version of it if you need reproducible installs.

Review any skill before you install it. A skill is instructions your coding agent follows.

## Connecting the RocketQ MCP server

The operating part of the skill needs the RocketQ MCP server.

1. Open the [MCP page in the RocketQ dashboard](https://dash.rocketq.app/settings/mcp) (Settings, MCP).
2. Create a token. A `read` token gets the read tools; a `write` token also gets the write tools.
3. Export the token as `ROCKETQ_MCP_TOKEN` in your shell.
4. Use the one-click or command-line install on that page for Cursor, Codex or Claude Code. It shows the server URL.

The token is a secret: never put it in this repository or in app code. Use a `read` token unless you want the agent to make changes.

## Security

To report a problem with this skill, see [SECURITY.md](SECURITY.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Releases follow [CHANGELOG.md](CHANGELOG.md).

## Legal

- **License.** MIT. See [LICENSE](LICENSE). Copyright SwiftLee B.V. The license covers this skill only. The RocketQ service and Swift SDK are governed by their own [terms](https://rocketq.app/terms) and [privacy policy](https://rocketq.app/privacy).
- **Trademarks.** This project is not affiliated with, endorsed by or sponsored by RevenueCat, Apple, Anthropic, Cursor or OpenAI. RevenueCat, Apple, App Store, iOS, macOS, Xcode, Swift, SwiftUI, Claude, Cursor, Codex and other names are trademarks of their owners, used here only to describe what the skill works with.
- **Not legal advice.** The sign-up form guidance (consent, double opt-in, unsubscribe, the App Store privacy label) describes general practice. Rules such as GDPR, ePrivacy, CAN-SPAM and the App Review Guidelines depend on where your customers live and on what your app does. Check them with your own advisor.
- **No warranty.** The skill is provided as is, as the license says. An agent can make mistakes. Review the changes it makes to your app and to your emails before you ship or publish them.
