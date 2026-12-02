# Contributing to the RocketQ Agent Skill

Thanks for helping. This skill is only as good as its accuracy: a wrong tool name or a wrong Apple API claim makes an agent do the wrong thing.

Read [AGENTS.md](AGENTS.md) first. It lists the hard rules (no secrets, no real app names, no internal infrastructure, no hard-coded key or version).

## What a skill is here

- `skills/rocketq/SKILL.md`: operating rules, task workflows, the topic router and a correctness checklist.
- `skills/rocketq/references/`: one file per topic, loaded on demand.
- `evals/evals.json`: prompts and the behaviours expected from an agent using the skill.

## Workflow

1. Branch from `main` and keep the change focused.
2. Edit the reference that owns the topic. Update `SKILL.md` only if a rule, workflow or router entry changes.
3. If you change a claim about an Apple API, check Apple's documentation and update its **Verified** or **Unverified** mark. Add what you could not check to the "Not verified" list.
4. If you change a tool name, an argument or a safety rule, check it against the RocketQ MCP server's tool list and keep `SKILL.md` and `operate-mcp.md` consistent.
5. Add or update an eval when you add or change a safety rule.
6. Validate the JSON files:

   ```bash
   for f in evals/evals.json plugin.json .claude-plugin/*.json .codex-plugin/plugin.json .cursor-plugin/plugin.json; do python3 -m json.tool "$f" > /dev/null && echo "ok $f"; done
   ```

7. Add a line to `CHANGELOG.md` under "Unreleased".
8. Open a pull request with a short summary and how you checked it.

## Quality bar

- Short sentences, concrete steps, no filler.
- Keep `SKILL.md` operational. Move depth into a reference.
- Do not add content for tools other than RocketQ, unless it is the vendor-neutral sign-up form guidance.
- Do not paste real tokens, keys, customer data or screenshots of the dashboard.

## Releases

Run the **Release** workflow from `main` with a new semantic version (for example `0.2.0`). It bumps the version in every manifest, commits, tags and creates a GitHub release. Update `CHANGELOG.md` first.

## Conduct

Be respectful and constructive. Assume positive intent.
