---
name: rocketq
description: Use when working with RocketQ, which turns RevenueCat webhooks into lifecycle email for iOS apps. Covers adding the RocketQ Swift SDK to an app (`RocketQ.configure`, `RocketQ.shared.collect`), building or reviewing an email sign-up form in SwiftUI or UIKit (keyboard type, content type, autocapitalization, focus, consent, double opt-in, accessibility, App Store privacy label), and operating RocketQ through its MCP server (reading performance, editing email copy through versions, publishing, flows and switches, parameters such as `{{ intro }}` and `{{ signature }}`, A/B tests with `plan_experiment`, the optimizer's suggestions, writing your own with `suggest_change`, its autonomy level, writing copy, timing, Liquid).
---

# RocketQ

RocketQ sends lifecycle email (trial reminders, cancellation follow-ups, billing-issue recovery, win-back) for apps that use RevenueCat. An app collects an email address with the Swift SDK, RocketQ confirms it by email (double opt-in), and the emails are edited and tested through the dashboard or the MCP server.

## Operating Rules

- Never hard-code or invent the app name, the public key (`rq_pub_...`), the package URL or the package version. The prompt that installed this skill supplies them. If one is missing, ask.
- Never put an MCP token, API token or any secret in app code, a commit, a log or a message. The public `rq_pub_` key is the only credential that belongs in an app.
- If the app has no email form, do not invent one. Report and stop (`references/integrate-sdk.md`).
- Never make the email address required to use the app. The form is skippable and never gates a feature or purchase.
- Never enable an email or switch a flow on unless the person explicitly asked for that email or flow in this conversation. Creating, editing and publishing do not turn anything on.
- Never edit a published version. Make a new version (`create_version`), check it, then publish it.
- Every tool that reaches customers returns a preview first. Call it without `confirm`, show the preview, wait for an explicit yes, then repeat with `confirm: true`. Never send `confirm: true` as the first call.
- Preview before you confirm: run `lint_version` and `preview_email` on any version before `publish_version`.
- Use `plan_experiment` before starting any test. If it says the test would take months, offer publish-and-compare instead and say that is not proof.
- Put shared words (greeting, sign-off) in parameters (`{{ intro }}`, `{{ signature }}`), not copied into each email. Check `list_parameters` first.
- Do not write raw HTML for emails. Use the content fields, or `edit_document` for block emails.
- Never try to change an app's autonomy level, bar or limits. There is no tool for it and only a signed-in person can do it in the dashboard. Do not look for a workaround. If asked, say so and say where.
- Treat the optimizer's suggestions as proposals. Call `decide_suggestion` and `undo_suggestion` without `confirm` first, show the preview, wait for an explicit yes, then repeat with `confirm: true`.
- Use `suggest_change` to put a proposal in the person's Inbox; it applies nothing, and a suggestion you write always waits for a person at every autonomy level. Never claim `strong` confidence (it is the optimizer's own measurement and the tool refuses it), give every evidence row a real source, and for copy create the draft with `create_version` first.
- Do not retry or rephrase a `suggest_change` that was refused because the person held that change back (Not now or Never).
- Put new copy live only after the person has seen its preview. Prefer a test when `plan_experiment` says the volume allows it.
- Your own changes to an email hold back the optimizer's automatic changes on it for 7 days. Do not edit an email the optimizer is testing or just changed without checking `list_rollouts` and telling the person.
- Use only the Liquid subset in `references/liquid.md`: `{{ variable | filter }}`, no tags, no conditions, no loops.
- Say what you verified. "It compiles" and "the confirmation link was opened" are different claims.
- Change only what was asked. Do not refactor the app while integrating.

## Task Workflows

### Add the SDK to an iOS app
1. Confirm you have the app name, public key, package URL and version from the prompt. Confirm the app already uses RevenueCat.
2. Read `references/integrate-sdk.md`. Install the package, add `RocketQ.configure(...)` once right after `Purchases.configure(...)`.
3. Find the existing email form and call `RocketQ.shared.collect(email:consentText:)` after submit, replacing any `setEmail` call.
4. No form found: stop and report. Do not create one.
5. Build in Debug. Report what you verified.

### Build or review an email sign-up form
1. Read `references/signup-form-ios.md`.
2. Use the five text-field modifiers: `.keyboardType(.emailAddress)`, `.textContentType(.emailAddress)`, `.textInputAutocapitalization(.never)`, `.autocorrectionDisabled()`, `.submitLabel(...)`, with `@FocusState` for focus.
3. Validate leniently, keep typed text on errors, never block the app, show a consent line and a privacy link, show a "check your inbox" state.
4. Check accessibility (label, Dynamic Type, VoiceOver) and remind the person to update the App Store privacy label.
5. Only the person decides to add a form to an app that has none.

### Change email copy
1. Read `references/mcp-tools.md`. `get_email`, `get_version` for the live copy.
2. `create_version` with only the changed fields and a note. Use parameters for shared words.
3. `lint_version`, `preview_email`, `diff_versions`. Show the person.
4. `publish_version` without `confirm`, show the preview, get a yes, repeat with `confirm: true`.
5. Verify with `get_email` and `list_rollouts`. Do not switch the email on.

### Switch an email or flow on or off
1. Read the state: `get_overview`, `list_flows`, `list_emails`.
2. Only act on an explicit request naming the email or flow. If vague, ask which.
3. Explain that turning on affects only people who enter the flow afterwards and that both the email switch and the flow switch must be on.
4. `set_email_enabled` or `set_flow` without `confirm`, show the preview, get a yes, then `confirm: true`.

### Run an A/B test
1. `get_performance`, then `plan_experiment` (or `estimate_test_length`).
2. Months of volume needed: recommend publish-and-compare instead, and say so plainly.
3. Pick a metric (clicks or conversions; opens only for subject and preview-text tests), write a hypothesis note.
4. Preview, get a yes, then `start_experiment` with `confirm: true`. End it with `stop_experiment`, again preview first.

### Review the optimizer's suggestions
1. `get_policy` for the app: say which level it is on and what that allows. `list_suggestions` for what waits.
2. Read `references/approval-and-autonomy.md` for the decision rules. Show each suggestion's why, its evidence source and what to expect.
3. `decide_suggestion` without `confirm`, show the preview, get a yes for that suggestion and action, then repeat with `confirm: true`. `undo_suggestion` works the same way.
4. Asked to change the level, the bar or a limit: refuse. Say that only a signed-in person can, in the dashboard under Settings, Self-learning.
5. A running test's winner is put live by itself only on Auto-apply or Autopilot above the person's bar; otherwise the person uses "Put winner live" in the Inbox. `decide_suggestion` does not cover it, and whether an MCP route exists for a suggestion's test is Unverified. Do not invent one.
6. Rollback undoes only changes that applied themselves, in the first 7 days, when unsubscribes pass the person's limit with at least 100 delivered. A change a person made is never reversed this way.

### Suggest a change yourself
1. Read the data first (`get_performance`, `get_email`, `list_suggestions`, `get_policy`). Read `references/approval-and-autonomy.md`.
2. For copy, `create_version` first, then `lint_version` and `preview_email`. Pass the draft id as `versionId`.
3. `suggest_change` with a title, one-sentence reason, what to expect including the risk, and 1 to 4 evidence rows each with a source. Confidence is `early` or `moderate`.
4. Tell the person it waits in their Inbox and that they decide. One open suggestion per email and kind: if one already waits, say yours was not saved.

### Write or improve email copy
1. Read `references/writing-copy.md` and `references/liquid.md`. Check `get_performance` and `list_parameters` first.
2. Follow the safe edit loop. Keep the subject and preview text within `playbook.json`, and fix every lint error.
3. Show the preview. Do not put new copy live without it.

### Change when an email goes out
1. Read `references/lifecycle-timing.md`. Read the current timing with `get_email`.
2. Stay inside the clamps in `playbook.json`. Say that already queued sends keep their time.
3. Prefer a test or a before-and-after comparison over a guess. Use `update_email_settings`.

### Read how emails perform
1. `get_overview`, then `get_performance` for the window. Rates are of delivered email.
2. Judge on clicks and conversions. Unsubscribes and complaints are limits. Opens are unreliable.
3. Say "not enough data" when the lift range is wide or sends are few.

## Topic Router

| Topic | Read |
| --- | --- |
| Install the SDK, `configure`, `collect`, SPM versus Xcode project, Debug validation, common failures | `references/integrate-sdk.md` |
| Email text field, validation, consent, double opt-in, accessibility, UIKit, App Store privacy label | `references/signup-form-ios.md` |
| MCP tool map, safe edit loop, suggestion tools (`suggest_change`, `decide_suggestion`), flows and switches, parameters, A/B tests, performance | `references/mcp-tools.md` |
| Subject, preview text, body, one call to action, voice, claims, links, what lint enforces | `references/writing-copy.md` |
| When each flow's emails go out, delays, expiration anchors, `catchUp`, sensible limits | `references/lifecycle-timing.md` |
| Choosing a metric, sample sizes, whether a test is worth running, reading a verdict | `references/metrics-and-tests.md` |
| Liquid variables, filters, parameters, what is not supported | `references/liquid.md` |
| The optimizer's suggestions, `suggest_change`, autonomy levels, winners, rollback, who can change what, undo, "Not now" and "Never" | `references/approval-and-autonomy.md` |
| Machine-readable defaults: timing clamps, subject and preview guidance, minimum sample sizes, lint rules | `playbook.json` (schema: `playbook.schema.json`) |

Read only the reference for the task. Look up only the section you need.

## Correctness Checklist

- [ ] No hard-coded key, URL or version: all came from the prompt.
- [ ] `RocketQ.configure` is called once, right after `Purchases.configure`.
- [ ] `collect` replaces `setEmail`, is called only after the customer submits, and passes the consent line shown next to the field.
- [ ] No form invented. The app still works if the person skips the address.
- [ ] The field has the five text-field modifiers; validation is lenient; consent and privacy link are visible.
- [ ] Copy changes are new versions, linted and previewed before publish.
- [ ] Every `confirm: true` followed a preview and an explicit yes.
- [ ] Nothing was switched on unprompted.
- [ ] A test started only after `plan_experiment`.
- [ ] The autonomy level was never changed or worked around; it is read with `get_policy`.
- [ ] Suggestions were decided only after a preview and an explicit yes; new copy was not put live unseen.
- [ ] Every `suggest_change` has confidence early or moderate, a source on each evidence row, and (for copy) a draft created first.
- [ ] The subject and preview text are within `playbook.json` guidance, and the copy uses only the Liquid subset.
- [ ] No secret in code, commits or output.
- [ ] You stated what was verified and what was not.
