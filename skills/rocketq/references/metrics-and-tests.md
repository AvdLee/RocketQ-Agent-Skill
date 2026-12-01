# Metrics and tests

Read this before you judge performance, plan a test or read a verdict. Numbers are also in `playbook.json`.

## Choose the metric

| Question | Metric | Why |
| --- | --- | --- |
| Did the email make people act? | `click` | A tracked click is a deliberate action. The default for most tests. |
| Did it lead to the goal (convert, renew, come back)? | `conversion` | Counts goal events within 14 days of the send, so it needs those days to pass before the result is final. |
| Is the subject or preview text better? | `open`, or `click` | Only for subject and preview-text tests. RocketQ's own note is that mail apps can preload opens, so opens overcount (not checked against any mail app's documentation: Unverified). Treat an open result as a hint and prefer clicks when the volume allows. |
| Is the email harming the list? | `unsubscribes`, `complaints` | Limits, never goals. A test stops by itself when a version is clearly worse on either. |

`open` is refused for tests that change the body.

## Is a test worth running

Run `plan_experiment` first (same inputs as the start tool; it changes nothing). It reports recipients needed per version, days needed at the current volume, and `feasible`.

1. `feasible: true` and the person wants a test: preview, yes, then `confirm: true`.
2. `feasible: false` (it would take longer than about eight weeks): do not start. Offer to publish the change and compare before and after with `get_performance`, and say that is not proof. Or choose a bigger change and a larger `relativeLift`, which needs fewer recipients.
3. Volume unknown: `estimate_test_length` first.

Why it is usually infeasible: the recipients needed grow as the baseline rate falls and as the lift you want to detect shrinks. For two versions at 95% confidence and 80% power, the recipients needed **per version** are about:

| Baseline rate | +20% relative lift | +30% | +50% |
| --- | --- | --- | --- |
| 2% | 21,100 | 9,800 | 3,800 |
| 5% | 8,200 | 3,800 | 1,500 |
| 10% | 3,800 | 1,800 | 700 |
| 20% | 1,700 | 800 | 300 |

These come from the standard two-proportion formula and are illustrative. The tool's own plan, based on the email's real baseline, is the authority. Each extra version tightens the bar, so three or four versions need more recipients per version than two.

Hard floors, from the tool:

- 2 to 4 versions, each with at least 10% of recipients. Give every version a share or none (even split).
- A version needs at least 30 delivered emails before the analysis reads it at all. Below that the state is "collecting".
- `get_performance` marks rates as not enough data below 100 delivered. Do not report a trend from fewer.
- One test per email at a time. Publishing and archiving are refused while a test runs.

Do not run a test when: the plan says months; the change is a matter of voice you could judge by reading; or the step sends fewer than a handful of emails a day. Rewrite, publish and compare 30-day windows instead, and say the limits of that.

## Writing the test

- Change one thing. Several changes at once teach nothing.
- State a hypothesis in `note`: what you change, why, and what you expect.
- Pick the metric before you start and do not change it afterwards.
- A subject test uses `start_subject_test`; preview text `start_preheader_test`. Keep each variant within the guidance in `references/writing-copy.md`.
- Recipients keep their version for good, so do not promise a quick undo.

## Reading a verdict

`get_experiment` reports per version: recipients, successes, rate, lift against the control with a 95% range, and a verdict.

- **collecting**: not enough data yet. Do nothing.
- **variant ahead**: not decisive. Do not stop on a lead.
- **clear winner**: the evidence cleared the bar. `stop_experiment` with `promote`, preview first.
- **no difference**: the test ended without a winner. Keep the control and say there was no detectable difference.
- Harm on unsubscribes or complaints: the test stops itself and the control goes to everyone. Tell the person.
- A lift whose range includes zero is noise, however large the lift looks. Say "not enough data".
- Never stop a test early because one version looks better. The tool already allows an early stop when the evidence is overwhelming.
- A conversion test is final only 14 days after the last send.

## Without a test

Compare windows before and after the change with `get_performance`. State: the dates, the delivered counts, the rates, what else changed (a promotion, a release, the season). Say plainly that this is not proof. Never report a before-and-after difference as the effect of the change.

## Optimizer suggestions

A suggestion's evidence carries its own confidence label (`strong`, `moderate`, `early`) and its source. Read both. An `early` signal is a reason to look, not to act. `strong` comes only from the optimizer's own measurement on the app's data; a suggestion an agent wrote is `early` or `moderate`. Never label your own suggestion `strong`. See `references/approval-and-autonomy.md`.

When you write a suggestion with `suggest_change`, every evidence row needs a source: the tool or window the figure came from. A small sample is `early`. Use `plan_experiment` or `estimate_test_length` to say how long a test would take before you offer one.

### A test the optimizer started

- A challenger that is clearly better goes live by itself only on Auto-apply or Autopilot, when it beats today by at least the person's bar and nobody changed the email after the test began. Otherwise the person sees **Put winner live** in the Inbox. `decide_suggestion` does not cover it; see `references/approval-and-autonomy.md`.
- If the challenger lost people to unsubscribes or complaints the test stops and the current version is back. A test that ends without a winner leaves the current version live.
- After a change applied itself, unsubscribes are watched for 7 days. If they pass the person's limit and at least 100 emails were delivered since, the change is undone. A before-and-after comparison you make later still follows the rules above.


## Not verified

- That subject length, preview-text length, send hour or an emoji changes any rate: no verified evidence in this skill.
- Any typical lift for lifecycle email. The research RocketQ drew on measures other settings (retail mail, open rates), so no effect size carries over to app customers.
