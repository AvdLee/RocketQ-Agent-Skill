# Approval and autonomy

Read this when the person asks about the optimizer, its suggestions, how much RocketQ may do on its own, or what you may change yourself. The tool details are in `references/mcp-tools.md` under "Suggestions and autonomy".

## Who can do what

| Action | Optimizer | You (through MCP) | A signed-in person |
| --- | --- | --- | --- |
| Raise a suggestion | yes | no | no |
| Read suggestions and the policy | n/a | `list_suggestions`, `get_policy` | dashboard |
| Decide a suggestion | only what the autonomy level allows | `decide_suggestion`, with a preview and the person's yes | dashboard |
| Undo an applied suggestion | no | `undo_suggestion`, same rule | dashboard (History) |
| Change the level, the bar for winners, the unsubscribe limit | no | **no tool exists** | dashboard, Settings, Self-learning |
| Lift a "Never suggest this" hold | no | no tool exists | dashboard, Settings, Self-learning |
| Add an email, switch one on, put new copy live without a test | **never, at any level** | only when the person explicitly asks | yes |

An agent can never raise its own autonomy. That is by design. Do not call another tool, edit a setting, or reword a request to get the same effect. If the person asks "set it to Autopilot": say that only they can, in the dashboard under Settings, Self-learning, and explain what each level does so they can choose. Offer to read the current level with `get_policy`.

## The three levels

The default for every app is Suggest.

- **Suggest**: nothing applies itself. Every suggestion waits for a person.
- **Auto-apply safe changes**: the optimizer may start a test, and apply a winner that clears the person's bar.
- **Autopilot**: the same, plus a timing change without a test when the evidence is strong, plus adding a draft.

Whatever the level:

- Adding an email, switching one on, and putting new copy live without a test never happen by themselves.
- A winner is applied only when it beats today by at least the person's bar (`minImprovement` from `get_policy`).
- A change is rolled back by itself when unsubscribes after it pass the person's limit (`maxUnsubscribe`). Whether that rollback runs today is Unverified: the product notes list it as not built yet. Do not tell the person it is a safety net they can rely on.
- A person or their agent that changed an email in the last 7 days wins: the optimizer only suggests on that email for the week and applies nothing to it, at any level.

## Reviewing a suggestion

For each suggestion tell the person:

1. **What**: the kind (timing, subject, copy, new email) and the change as now against proposed.
2. **Why**: the evidence rows and where each figure comes from. Say the confidence label (`strong`, `moderate`, `early`).
3. **What to expect**: what is compared, what is not promised, how long a test would take at this volume. If the volume is too small to test, say that a change put live without a test is not proof.
4. **The actions on offer** and which you recommend:
   - `run_test` for subject and copy, when the plan says the volume allows it.
   - `put_live` changes it for everyone now, queued emails included for copy and subject. For timing it changes the email's delay; queued sends keep their time.
   - `add_draft` for a new email is the cautious choice: nothing reaches customers and the email stays off.
   - `add_live` adds the email and switches it on, for people who enter the flow afterwards. Only when the person asked for it.
   - `later` or `never` to hold it back (below).

Then follow the loop: `decide_suggestion` without `confirm`, show the preview, get a yes for this suggestion and this action, repeat with `confirm: true`, verify with `list_suggestions` and `list_rollouts`.

If the email changed after the suggestion was written, the suggestion is refused and closed. Read the list again. A fresh suggestion follows when there is a reason.

## Before you edit an email the optimizer touches

- `list_rollouts` shows who changed what and when, including optimizer changes. Read it first.
- Your edit holds back automatic changes on that email for 7 days. Say so: "I'm changing this email, so the optimizer will only suggest on it until next week."
- Do not edit an email while a test the optimizer started is running on it. Publishing is refused during a test anyway; wait or stop the test with the person's agreement.
- If you want a change to stay, make it as a new version, not a workaround around a suggestion.

## Holding back: "Not now" and "Never suggest this"

- `later` ("Not now"): that kind of change on that email is not suggested again for 90 days. Use it when the timing or tone is wrong.
- `never` ("Never suggest this"): that kind of change on that email is not suggested again until a person allows it in Settings, Self-learning. No tool lifts it. Tell the person this before you use it.
- Both need `confirm: true` after a preview, like everything else. Use them only when the person asked to dismiss the suggestion. Do not dismiss to tidy a list.
- Pass a short `reason`; it is kept with the hold.

## Undo

`undo_suggestion` after an applied suggestion puts the earlier state back: the previous timing (emails already queued keep their time), the previous live version, or, for an added email, it switches the email off and archives it. Preview first, confirm after a yes. It cannot undo a suggestion that is not `applied`. To end a test that is `running`, use `stop_experiment`.

## If something goes wrong

- "No suggestion ...": the id is wrong or belongs to another account. Call `list_suggestions`.
- "already ...": the suggestion was decided. Read its status.
- "The email changed after the suggestion was written": read it again.
- A refusal that says only a person can do it: stop. Do not retry. Tell the person.
