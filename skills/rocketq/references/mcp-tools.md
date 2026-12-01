# RocketQ MCP tools and the safe edit loop

RocketQ exposes an MCP server. Use it to read how emails perform and to change email copy, flows, switches and tests. This file maps the tools and sets the order to use them in.

## How the system is shaped

- An **app** has **flows** (lifecycle sequences such as a trial or a cancellation follow-up). A flow has **emails** in order, each with a delay (after an event, or relative to the subscription end).
- An email has **versions**. Statuses: `draft`, `live`, `testing` (in an A/B test), `previous` (was live), `retired` (lost a test).
- **Published versions never change.** To edit one, make a new draft version, check it, then publish it.
- A queued send does not store its copy. The live version (or the test arm) is rendered when the send goes out, so publishing also changes emails that are already queued.
- An email is sent only when **its own switch is on** (`set_email_enabled`) **and its flow's master switch is on** (`set_flow`). New emails and the emails of a newly connected app start off.
- Turning something on only affects people who enter the flow afterwards. Nobody already in the flow is backfilled. Turning an email off, or pausing its flow, cancels its queued sends.
- Emails can use **parameters**: named texts such as `{{ intro }}` (how an email opens) and `{{ signature }}` (how it ends), plus any the app adds.
- RocketQ's optimizer, and agents like you, put **suggestions** in the person's Inbox: proposed changes (timing, subject, copy, a new email) that wait for a person. How much it may do on its own is the app's **autonomy level**, which only a signed-in person can change. See "Suggestions and autonomy".

## Connect

Create a token in the dashboard under Settings, MCP. It is shown once. A `read` token gets the read tools only; a `write` token also gets the write tools. If a write tool is missing from your tool list, the token is read-only: say so and ask for a write token, do not look for a workaround.

The dashboard shows the exact server URL and one-click or command-line installs for Cursor, Codex and Claude Code. They read the token from the environment variable `ROCKETQ_MCP_TOKEN`, so no configuration file contains the secret. Never write the token into a file, a commit, a log or a message.

## Tool map

### Read (safe, change nothing)

| Tool | Use it to |
| --- | --- |
| `get_overview` | See per app: emails on, queued sends, emails that need attention, running tests. Start here. |
| `list_apps` | List apps with how many emails are on. |
| `list_flows` | List flows, their goal, holdout and (with `appId`) master switch and how many emails are on. |
| `list_emails` | List an app's emails in flow order with live version, drafts and running tests. Filter by `flow`. |
| `get_email` | One email: timing, all versions with status, running test, last test. |
| `get_version` | A version in full: subject, preview text, layout, content, lint result. |
| `diff_versions` | What differs between two versions of one email. |
| `preview_email` | Render a version for a sample recipient: subject and plain text; `includeHtml` for HTML. |
| `lint_version` | Check for empty parts, unknown variables, broken links, layout limits. |
| `list_parameters` | The app's parameters with their text, a rendered example, which emails use them, and recent changes. |
| `get_performance` | Delivered, click rate, unsubscribes, complaints, conversions, per email and version, with lift during a test. |
| `plan_experiment` | Check a test before starting it: shares, metric, recipients needed, days needed. Changes nothing. |
| `estimate_test_length` | Recipients and days needed for a given lift, without choosing versions. |
| `list_experiments`, `get_experiment` | Tests and their verdicts. |
| `list_suggestions` | The optimizer's suggestions for an app (`appId`, optional `status`): what it would change, why, the evidence and its source, what to expect, and the actions on offer. Also returns the app's policy. Without `status` it lists open and running ones; `applied`, `dismissed`, `expired` and `undone` are the history. |
| `get_policy` | The app's autonomy level (`suggest`, `safe` or `autopilot`), the bar a winner must clear and the unsubscribe limit. Read only. |
| `list_rollouts` | History: publishes, rollbacks, tests, edits, who and when. |
| `search_contacts`, `get_contact` | Find a person; see their enrollments, sends and reactions. |
| `list_sends`, `get_send` | The send log; why a send was cancelled; what was sent. |

Block emails (layout `document`) add: `get_document`, `describe_blocks`, `list_images`.

### Write (change something)

| Tool | Effect | Needs `confirm: true`? |
| --- | --- | --- |
| `create_email` | New email in a flow. Starts as a draft v1 and **off**. | no (sends nothing) |
| `duplicate_email` | Copy an email to a draft. | no |
| `update_email_settings` | Name and timing. Queued sends keep their time. | no |
| `reorder_emails`, `archive_email` | Order; retire an email (no longer sent, history stays). | no |
| `create_version` | New draft from another version with changes. The way to edit a published email. | no (drafts are never sent) |
| `update_draft`, `discard_draft` | Edit a draft in place; delete a never-used draft. | no |
| `edit_document` | Change a block email through targeted operations; saves the draft. Supports `dryRun` and `baseEtag`. | no (draft only) |
| `add_image` | Add an image for block emails. | no |
| `publish_version` | Make a version live for everyone, queued emails included. Refused while a test runs. | **yes** |
| `rollback` | Go back to the previous or a chosen version. | **yes** |
| `set_email_enabled` | Switch one email on or off. | **yes to switch on** |
| `set_flow` | Master switch, holdout percent, goal window. | **yes to switch on** |
| `set_parameter`, `remove_parameter` | Change shared text. Live at once and not versioned. | **yes** |
| `start_experiment`, `start_subject_test`, `start_preheader_test` | Split an email between 2 to 4 versions. | **yes** |
| `stop_experiment` | End a test; `keep_control` or `promote`. | **yes** |
| `suppress_contact` | Stop all email to an address. No tool undoes it. | **yes** |
| `decide_suggestion` | Act on one suggestion with an action it offers (`put_live`, `run_test`, `add_live`, `add_draft`), or hold it back (`later`, `never`). | **yes** |
| `undo_suggestion` | Put back what an applied suggestion changed. | **yes** |
| `suggest_change` | Write a subject, timing, copy or new-email suggestion into the person's Inbox. Applies nothing itself. | no (it only adds to the Inbox) |
| `send_test` | Send one version to the account owner's address only, marked `[Test]`. | no |

Without `confirm: true`, a guarded tool changes nothing and returns a preview. That is the point: use it.

## The safe edit loop

Follow this order for any change to email copy.

1. **Read first.** `get_email` for the email, then `get_version` for the live version. For performance questions, `get_performance` before deciding anything.
2. **Make a draft.** `create_version` with only the fields that change (`subject`, `preheader`, `layout`, `content`, and a `note` saying why). Content fields replace; set a field to `null` to remove it. For block emails use `get_document` then `edit_document` (try `dryRun: true` first, pass `baseEtag` from `get_document`).
3. **Check it.** `lint_version`, then `preview_email` (with `includeHtml` if layout matters). Fix every lint problem. Read the preview text as a customer would: greeting, links, signature, missing variables.
4. **Compare.** `diff_versions` between the draft and the live version, and show the person the difference.
5. **Show the person the preview** and wait for an explicit yes to publish this version of this email.
6. **Publish with a preview first.** Call `publish_version` **without** `confirm` and read the result: what changes, how many sends are queued, whether the email is on. Show it. Only after the person agrees, repeat the call with `confirm: true`.
7. **Verify.** `get_email` shows the version as live; `list_rollouts` shows the entry. If something is wrong, `rollback` (also preview first).

Rules inside the loop:

- Never edit a published version. There is no tool for it and you must not try to work around that.
- Never call `publish_version` or any guarded tool with `confirm: true` as the first call. The first call is the preview.
- A "yes" covers one change. A different version, email or tool needs its own preview and its own yes.
- If `lint_version` reports a problem, do not publish. Fix it or tell the person why it stays.
- If a test is running on the email, `publish_version` is refused. Stop or finish the test first, with the person's agreement.
- `send_test` goes only to the account owner. It is the right way to see real rendering; it never reaches customers.

## Suggestions and autonomy

Suggestions are proposals for a person to review in their Inbox. A suggestion is not a change: nothing in it has happened until a person (or their agent, with the person's yes) decides it, or the app's autonomy level lets that kind of change apply itself.

### Who writes them

- **The optimizer** writes **timing** suggestions only, from the app's own data (see "Timing suggestions" below). It cannot write words.
- **An agent** writes **subject**, **copy** and **new email** suggestions with `suggest_change`, and may also write timing ones. Those are the agent's proposals, not measurements.

### What a suggestion is

- Kinds: `timing` (move an email's delay), `subject` (a different subject line), `copy` (a new draft version of an email's text) and `new_email` (an email to add to a flow).
- Each one carries a title, the change as now against proposed, evidence rows with where each figure comes from, a confidence label (`strong`, `moderate` or `early`), what to expect, and the actions on offer. `origin` says who wrote it. Show the person the why and the expected result before you act. Never act on a title alone.
- `strong` is reserved for the optimizer's own measurements. A suggestion you write is `early` or `moderate`.
- Actions: `put_live` (change it for everyone now), `run_test` (A/B test it), `add_live` (add the email and switch it on), `add_draft` (add the email as a draft). Only the actions listed on that suggestion can be used. Not every kind offers every action, and a kind of change the engine cannot carry out yet is never offered. A subject offers `run_test` first and `put_live`; copy offers `put_live`; timing offers `put_live`; a new email offers `add_live` and `add_draft`.
- Statuses: `open` (waiting), `running` (a test it started is running), `applied`, `dismissed`, `expired` (the email changed after the suggestion was written, so it was closed) and `undone`. The `decision` field says how a suggestion was closed when no person pressed an action: `auto` (applied itself), `stop` (a person stopped its test), `no_winner` (the test ended without a winner), `harm` (the test stopped for unsubscribes or complaints) or `rollback` (undone on its own, see below).
- A list can be empty. Say so; do not invent suggestions. The optimizer's own pass may not run for every account yet (Unverified per account).

### Writing a suggestion: `suggest_change`

`suggest_change` puts a change into the person's Inbox. The call itself changes nothing in any email, whatever the autonomy level.

Arguments: `appId`; `kind` (`subject`, `timing`, `copy`, `new_email`); `flow` (the flow id from `list_flows`); `emailId` (not for `new_email`); `title` (what changes, in plain words); `lead` (one sentence on why); `expected` (what to expect, including the risk); `evidence` (1 to 4 rows, each with `value`, `text` and `source`); `confidence` (`early` or `moderate`, default `early`); and what the kind needs: `subject`, `delayHours`, `versionId` or `email`. It needs a `write` token.

Rules:

- **Evidence needs a source.** Every row says where its number or observation comes from (for example `get_performance` for a window, or a flow's own history). Never invent a figure or a source. If you have no evidence, say that in the text, use `early`, and let the person decide.
- **Never claim `strong`.** The tool refuses it. Use `early` for a hunch or a small sample, `moderate` for a clear pattern you checked in the data. Say so to the person in plain words; do not describe your own suggestion as measured by the optimizer.
- **Copy needs a draft you created first.** Call `create_version` (with the changed fields and a `note`), run `lint_version` and `preview_email`, then pass that draft's id as `versionId`. The tool refuses a version that is not a draft of that email. Creating the draft is a recorded change to the email, so it holds back the optimizer's automatic changes on that email for 7 days (see below).
- **One open suggestion per email and kind.** A second call returns the suggestion that already waits and does not replace it. If the person wants different wording, tell them the first one is still open; do not assume yours was saved.
- **Held-back items are refused.** If the person chose Not now or Never for that kind of change on that email, the tool returns `suggested: false` and says why. Do not retry, rephrase or change the kind to get around it.
- Stay inside the limits in `playbook.json` (timing clamps, subject and preview length). A suggestion you write is held to the same guidance as an edit.
- A `new_email` suggestion carries the whole email; its content follows the same rules as `create_email` (Liquid subset, no raw HTML).
- Tell the person it is in their Inbox and that they decide. They can also ask you to approve it with `decide_suggestion`, which needs its own preview and yes.
- On an app whose level applies safe changes, the optimizer's own pass may later start the A/B test that an open subject suggestion offers, if nobody changed that email in the last 7 days. Say so before you write one. A test is not a change for everyone. Copy, new emails and timing suggestions you write never apply themselves: they need a person (timing without a test needs strong evidence, which you cannot claim). Whether a test that would take months is refused at that point is Unverified.

### Autonomy: the three levels

The level is a per-app setting. The default is **Suggest**.

| Level (`get_policy`) | Name in the dashboard | What may apply itself |
| --- | --- | --- |
| `suggest` | Suggest | Nothing. Every suggestion waits for a person. |
| `safe` | Auto-apply safe changes | Starting a test, and putting a test's winner live when it clears the person's bar. |
| `autopilot` | Autopilot | The same, plus a timing change without a test when the evidence is `strong`, plus adding a draft. |

At every level, the optimizer never adds an email, switches one on, or puts new copy live without a test by itself. Those stay with the person.

`get_policy` also returns two limits the person chose: the bar a winner must clear before it is applied (`minImprovement`, a fraction: `0.3` means 30% better than today) and the unsubscribe limit after a change (`maxUnsubscribe`, a fraction of recipients). Read them; never state them from memory.

**There is deliberately no tool to change the policy, the bar or the limit.** Only a signed-in person can, in the dashboard under Settings, Self-learning. If asked to raise the level ("let it run on autopilot"), do not look for a workaround and do not edit settings through any other tool. Say that only the person can change it and where, and offer to explain what each level does.

### Human wins for 7 days

If a person or their agent changed an email in the last 7 days, the optimizer does not apply anything to it by itself, whatever the level. It can still suggest. Your own changes through this server count, so an edit you make holds back automatic changes on that email for a week. The change has to be recorded in the email's history (`list_rollouts`): a new version (a draft counts), a publish, a timing change, a test. Whether an in-place draft edit is recorded is Unverified. Writing a suggestion is not an edit.

Also: a suggestion is refused if the email's live version or timing changed since the suggestion was written. Read it again with `list_suggestions`; a fresh one follows when there is a reason.

### Running tests and winners

- A test a suggestion started shows as `running`. When its challenger is clearly better, the optimizer puts it live by itself only on **Auto-apply** or **Autopilot**, when the winner clears the person's bar, and nobody changed the email after the test began. Only changes after the test began count, and only within the last 7 days; the test's own start (including one begun by approving a suggestion) is not an edit.
- Otherwise the Running tab in the Inbox offers **Put winner live** and a person decides.
- `decide_suggestion` does not cover "Put winner live": its actions are only `put_live`, `run_test`, `add_live`, `add_draft`, `later` and `never`. There is no suggestion-specific tool for it. The general `stop_experiment` with `outcome: promote` (preview, yes, `confirm: true`) ends a test and makes a version live, and the optimizer's next pass closes the suggestion as applied. Whether that is an intended route for a suggestion's test is Unverified; say so, and do not claim to have used "Put winner live".
- A test that ended without a winner closes its suggestion as dismissed (`no_winner`); the current version stays live.

### Automatic rollback

A change that **applied itself** is undone automatically when, in the first 7 days after it, unsubscribes among the emails sent since pass the person's limit (`maxUnsubscribe`), and only once at least 100 of those emails were delivered. Less than that proves nothing, so nothing is undone. It is the same undo as `undo_suggestion`; the suggestion is then `undone` with decision `rollback`. Emails already queued keep their time.

- **A change a person made is never reversed this way.** That includes a suggestion decided through `decide_suggestion`: the person's yes makes it theirs.
- It is a net, not a promise. Tell the person it covers only changes that applied themselves, only for 7 days, only on unsubscribes (not on clicks or complaints), and not on very small volumes.

### Timing suggestions from the optimizer

The optimizer writes a timing suggestion from the app's own people who reached the flow's goal. It looks at an enabled email that goes out a fixed time after an event, and at how many of those people reached the goal before the email went out. It suggests a shorter delay only when at least 30 people reached the goal and at least 40% of them did so before the email was sent. Win-back flows are left out: there, reaching the goal says nothing about when to write. So are flows without a goal, emails timed against the end date, and emails that already go out very soon after the event. The optimizer never writes subject, copy or new-email suggestions.

When you read one, check its evidence rows: they show the share, the number of people and the window. A timing change is offered as `put_live` only (no test). Whether the change helped is for `get_performance` to show later, and a before-and-after comparison is not proof.

### The weekly digest

RocketQ emails the owner a digest on Monday of what waits in the Inbox, what applied itself that week, what was rolled back and which tests ended without a winner. It sends nothing when there is nothing to say. You do not send it, schedule it or change it. Do not promise a person a digest; whether it reaches a given account is Unverified.

### Deciding a suggestion

1. `list_suggestions` for the app. Read the evidence, the source of each figure, and the actions on offer.
2. Pick the action the person wants. If they have not said, recommend the suggestion's primary one and say why. A `new_email` suggestion is created off unless the person chooses `add_live`, and then say that switching on only reaches people who enter the flow afterwards.
3. Call `decide_suggestion` **without** `confirm`. It only returns a preview: the summary, what it expects and the actions. Nothing changes. For `later` and `never` it also only previews.
4. Show the preview. Wait for an explicit yes for this suggestion and this action.
5. Repeat the call with `confirm: true`. Pass a short `reason` for `later` or `never`.
6. Verify with `list_suggestions` (status) and `list_rollouts`.

Rules:

- Never send `confirm: true` as the first call, here as everywhere.
- `put_live` on `copy` or `subject` changes what everyone gets, queued emails included. Prefer `run_test` when `plan_experiment` says the volume allows it. When the volume is too small to test, say that putting new copy live without a test is not proof of improvement, and show a preview first. Do not put new copy live without the person seeing the preview.
- `decide_suggestion` with `later` holds that kind of change on that email back for 90 days. `never` holds it back until a person allows it again in the dashboard (Settings, Self-learning); no tool lifts it. Use them only when the person asked to dismiss the suggestion. Do not use `never` to make a list shorter.
- `undo_suggestion` puts back what an applied suggestion changed: the earlier timing (emails already queued keep their time), the previous live version, or it switches off and archives the email it added. Preview first, then confirm. It only works on an `applied` suggestion. A test that is still `running` is ended with `stop_experiment`, not undone.
- Optimizer changes appear in `list_rollouts` like any other change. Check it before you edit an email the optimizer touched.

## Switches and flows

- Read the state with `get_overview` or `list_flows` and `list_emails` before touching a switch.
- **Never enable an email, or switch a flow on, unless the person explicitly asked for that email or flow in this conversation.** Creating, editing and publishing a version do not imply turning anything on. A request to "improve the trial email" is not a request to turn it on.
- Do not pass `enabled: true` to `create_email`. Leave new emails off.
- To switch on: call `set_email_enabled` (or `set_flow`) without `confirm`, show the preview (who is affected, how many sends, whether the email is also gated by its flow), get an explicit yes, then repeat with `confirm: true`.
- If the person asked to turn on an email and its flow is off (or the other way round), say that the email will still not send, and ask before changing the second switch.
- Pausing a flow (`enabled: false`) keeps each email's own switch and cancels queued sends. Say that.
- Turning an email on does not send to people already in the flow. If the person expects that, correct the expectation.
- If a request is vague ("turn on my trial emails"), ask which emails, in which app and flow, and tell the person what turning on does (above) before you call anything.
- `suppress_contact` has no undo. Ask for the exact address and app, and say it cannot be undone.

## Parameters

- Parameters are shared texts used through Liquid: `{{ intro }}` opens an email, `{{ signature }}` ends it, `{{ name_fallback }}` is the fallback name. An app can add its own, such as `{{ author }}`.
- **Use a parameter instead of copying the same words into several emails.** If a greeting or sign-off appears in more than one email, check `list_parameters` and use the tag.
- To change the opening or closing of every email, change the parameter, not each email. `set_parameter` is live at once for every email that uses it, queued emails included, and is not versioned like an email. So it needs the same preview, a yes, and `confirm: true`, and the preview lists the emails affected.
- A parameter value is written like an email paragraph: `**bold**`, `_italic_`, `[label](https://...)`, line breaks kept. It may use `{{ first_name }}`, `{{ app_name }}`, `{{ sender_name }}` and other parameters.
- `remove_parameter` is refused while an email or another parameter still uses it.
- Variables available in copy: `{{ first_name | default: name_fallback }}`, `{{ app_name }}`, `{{ sender_name }}`, `{{ expires_on }}`, `{{ email | url_encode }}`, and the app's parameters. An unknown variable is a lint problem.
- Copy supports `**bold**`, `_italic_` and `[links](https://...)`. Do not write raw HTML for an email.
- Reply-to and sender settings are not parameters; they are set in the dashboard.

## Testing: plan first

1. Call `plan_experiment` (same inputs as `start_experiment`, changes nothing). Read shares, metric, recipients needed per version, and how many days that takes at current volume.
2. Volumes are often small. If the plan says months, **do not start the test.** Offer to publish the change and compare before and after with `get_performance`, and say plainly that a before-and-after comparison is not proof. `estimate_test_length` helps choose between the two.
3. Choose the metric: clicks or conversions by default. Opens are unreliable (mail apps preload them) and are only allowed for subject and preview-text tests. Use unsubscribes and complaints as guardrails, not as the goal.
4. State a hypothesis in `note`.
5. Show the plan and get a yes. Call `start_experiment` (or `start_subject_test`, `start_preheader_test`) without `confirm` first, read the preview, then with `confirm: true`.
6. While a test runs, read `get_experiment`. Do not stop a test early because one arm is ahead; the tool reports the verdict (collecting, variant ahead, clear winner, no difference). A test stops by itself if a version hurts unsubscribes or complaints.
7. End it with `stop_experiment`: `keep_control` or `promote`, preview first.

Each arm needs a share; give every arm a share or none (even split). Recipients keep their version for good.

## Reading performance honestly

- Rates are of delivered email. Opens are shown but unreliable.
- `enoughData` and the lift range matter: a small lift with a wide range is noise. Say "not enough data" when that is the case.
- Judge on clicks and conversions. Treat unsubscribes and complaints as limits.
- Do not report a trend from a handful of sends.

## Errors

- A tool error carries a message that says what to fix. Read it; do not retry the same call unchanged.
- "No app / No email / No version" means the id is wrong or belongs to another account. Use `list_apps`, `list_emails`.
- Do not use ids from memory or from an earlier session. Read them again.
