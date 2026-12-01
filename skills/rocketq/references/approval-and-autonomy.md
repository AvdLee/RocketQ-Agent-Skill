# Approval and autonomy

Read this when the person asks about the optimizer, its suggestions, how much RocketQ may do on its own, or what you may change yourself. The tool details are in `references/mcp-tools.md` under "Suggestions and autonomy".

## Who can do what

| Action | Optimizer | You (through MCP) | A signed-in person |
| --- | --- | --- | --- |
| Raise a suggestion | timing only, from the app's own data | `suggest_change`: subject, timing, copy or new email. It applies nothing | no |
| Read suggestions and the policy | n/a | `list_suggestions`, `get_policy` | dashboard |
| Decide a suggestion | only what the autonomy level allows | `decide_suggestion`, with a preview and the person's yes | dashboard |
| Undo an applied suggestion | yes, automatically, for a change that applied itself and lost people (see below) | `undo_suggestion`, same rule | dashboard (History) |
| Put a running test's winner live | by itself, only on Auto-apply or Autopilot and only above the person's bar | no suggestion tool covers it (see below) | dashboard, Running tab, "Put winner live" |
| Change the level, the bar for winners, the unsubscribe limit | no | **no tool exists** | dashboard, Settings, Self-learning |
| Lift a "Never suggest this" hold | no | no tool exists | dashboard, Settings, Self-learning |
| Add an email, switch one on, put new copy live without a test | **never, at any level** | only when the person explicitly asks | yes |

An agent can never raise its own autonomy. That is by design. Do not call another tool, edit a setting, or reword a request to get the same effect. If the person asks "set it to Autopilot": say that only they can, in the dashboard under Settings, Self-learning, and explain what each level does so they can choose. Offer to read the current level with `get_policy`.

## The three levels

The default for every app is Suggest.

- **Suggest**: nothing applies itself. Every suggestion waits for a person.
- **Auto-apply safe changes**: the optimizer may start a test, and put a test's clearly better challenger live when it clears the person's bar.
- **Autopilot**: the same, plus a timing change without a test when the evidence is strong, plus adding a draft.

Whatever the level:

- Adding an email, switching one on, and putting new copy live without a test never happen by themselves.
- A winner is applied only when it beats today by at least the person's bar (`minImprovement` from `get_policy`).
- A change that applied itself is undone automatically when unsubscribes in the first 7 days pass the person's limit (`maxUnsubscribe`), once at least 100 of the emails sent since were delivered. A change a person made is never reversed this way (see "Rollback").
- A person or their agent that changed an email in the last 7 days wins: the optimizer only suggests on that email for the week and applies nothing to it, at any level. Writing a suggestion is not an edit; creating a draft is.

## Reviewing a suggestion

For each suggestion tell the person:

1. **What**: the kind (timing, subject, copy, new email) and the change as now against proposed.
2. **Why**: the evidence rows and where each figure comes from. Say the confidence label (`strong`, `moderate`, `early`) and who wrote it (`origin`). `strong` comes only from the optimizer's own measurement; a suggestion written by an agent is never strong.
3. **What to expect**: what is compared, what is not promised, how long a test would take at this volume. If the volume is too small to test, say that a change put live without a test is not proof.
4. **The actions on offer** and which you recommend:
   - `run_test` for a subject (and for copy if it is offered), when the plan says the volume allows it.
   - `put_live` changes it for everyone now, queued emails included for copy and subject. For timing it changes the email's delay; queued sends keep their time.
   - `add_draft` for a new email is the cautious choice: nothing reaches customers and the email stays off.
   - `add_live` adds the email and switches it on, for people who enter the flow afterwards. Only when the person asked for it.
   - `later` or `never` to hold it back (below).

Then follow the loop: `decide_suggestion` without `confirm`, show the preview, get a yes for this suggestion and this action, repeat with `confirm: true`, verify with `list_suggestions` and `list_rollouts`.

If the email changed after the suggestion was written, the suggestion is refused and closed. Read the list again. A fresh suggestion follows when there is a reason.

## Writing suggestions yourself

Use `suggest_change` when you see something worth changing but the person has not asked you to change it, or when a change is theirs to approve.

- It only adds to the person's Inbox. The call applies nothing. Say that it is waiting for them.
- Confidence is `early` or `moderate`, never `strong`. Say plainly which it is and why. Never present your suggestion as something the optimizer measured.
- Every evidence row has a source. Take figures from the tools (`get_performance`, `get_experiment`, `list_sends`), name the window, and never invent a number. If you have no evidence, say so and use `early`.
- For copy, create the draft first with `create_version`, lint and preview it, then pass its id. Creating the draft is an edit and holds back automatic changes on that email for 7 days.
- One open suggestion per email and kind. If one already waits, you get that one back and yours is not saved; tell the person.
- If the person held that kind of change back (Not now, Never), the tool refuses. Do not retry or work around it.
- A suggestion you write always waits for a person, at every autonomy level. The optimizer never applies, tests or promotes it; only suggestions the optimizer wrote itself can apply themselves. Say that to the person.
- If the person then says "go ahead", use `decide_suggestion` with its own preview and yes.

## Tests and winners

- When a test's challenger is clearly better, it goes live by itself only on Auto-apply or Autopilot, when it beats today by at least the person's bar, and nobody changed the email after the test began (only changes in the last 7 days count). The test's own start is not an edit, so approving a test does not block this.
- Otherwise the Inbox's Running tab shows **Put winner live** and the person decides.
- `decide_suggestion` cannot do it. No tool is made for it. Do not invent one. The general `stop_experiment` with `outcome: promote` ends a test and makes a version live (preview, yes, confirm); whether that is the intended route for a suggestion's test is Unverified, so say so before you use it, and do not say you pressed "Put winner live".
- A test that ended without a winner closes as dismissed and the current version stays live.

## Rollback

- If a change **applied itself** and, within the first 7 days, unsubscribes among the emails sent since exceed the person's limit, the change is undone automatically. At least 100 delivered emails since the change are needed; on fewer, nothing is undone.
- A change a person made, including one they approved or you decided with their yes, is never reversed this way.
- It covers unsubscribes only. Tell the person it is a net for self-applied changes, not a guarantee, and that they can always undo from History or ask you for `undo_suggestion`.
- The suggestion then shows as `undone` with decision `rollback`, and the digest lists it.

## The weekly digest

RocketQ emails the owner on Mondays what waits in the Inbox, what applied itself, what was rolled back and which tests ended without a winner. Nothing to report, nothing sent. You neither send nor change it. Whether it reaches a given account is Unverified.

## Where timing suggestions come from

The optimizer writes timing suggestions from the app's own people who reached the flow's goal: at least 30 of them, at least 40% of whom reached it before the email went out. Win-back flows are excluded. Subjects, copy and new emails are never written by the optimizer; they come from an agent. See `references/lifecycle-timing.md`.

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
- `suggest_change` returns `suggested: false`: the person held that kind of change back for that email. Stop, tell them, do not rephrase.
- A refusal that says only a person can do it: stop. Do not retry. Tell the person.
