# Lifecycle timing

Read this before you add an email to a flow or change when one goes out. The numeric limits are in `playbook.json`. They are guidance: starting points and guard rails for an agent, not measured optima.

## How timing works

- Each email has a **delay in hours** and an **anchor**.
  - Anchor `event`: hours after the event that set the flow off (trial started, payment failed, subscription ended).
  - Anchor `expiration`: hours relative to the end of the trial or subscription. A **negative** delay is before the end (`-24` means a day before).
- `update_email_settings` changes `delayHours`, `anchor`, `catchUp` and `scaleToPeriod`. Sends already queued keep the time they were queued for.
- `catchUp` (on an `expiration` anchor): if the date has already passed when the customer enters the flow, send now instead of skipping the email. Use it for a reminder that is still useful late. Do not use it for tips.
- `scaleToPeriod` (on a negative `expiration` delay): the lead time shrinks on short plans and the email is skipped when the plan is too short for a useful reminder. The auto-renew flow uses it so a yearly plan gets a long lead time, a monthly plan less, and a weekly plan none.
- An email goes out only when its own switch and its flow's switch are both on. Timing never switches anything on.
- The app's actual delays may differ from the starter ones below. Read them with `get_email`; never assume.

## The starter flows

A newly connected app begins with these. Flow ids and names are what `list_flows` returns. Delays are hours.

| Flow | Starts when | Starter emails (delay, anchor) | Ends on |
| --- | --- | --- | --- |
| Trial onboarding (`trial-onboarding`) | A trial starts | Welcome (1, event); trial ending (-24, expiration) | The trial converts or is cancelled, expires, or is refunded; or a one-time purchase |
| Trial cancelled follow-up (`trial-cancelled`) | Someone turns off a trial | Follow-up (2, event) | The customer turns it back on, converts, the trial expires, or a refund |
| Billing issue recovery (`billing-issue`) | A payment fails | Fix payment (1, event); last call (72, event) | The subscription renews or comes back, expires, or is refunded |
| Auto-renew turned off (`renewal-off`) | A paying customer turns off auto-renew | Check-in (-720, expiration, scaled to the plan) | The customer turns it back on or it renews; or it expires or is refunded |
| Expired win-back (`expired-winback`) | A trial or subscription ends | Value email (168, event); offer (720, event) | A new trial, purchase or resubscription; or a refund |
| Expired subscription win-back (`subscription-winback`) | A subscription ends | Thanks (168, event); offer (720, event) | A new trial, purchase or resubscription; or a refund |
| Post-trial follow-up (`post-trial-followup`) | A trial ends without converting | None in the starter | Same as win-back |
| Review request (`review-request`) | A trial converts or a subscription starts | Ask (336, event) | The customer cancels, has a billing issue, expires, or is refunded |

Overlap rules you must respect:

- Once an app has an email of the paying-customer win-back flow switched on, expired subscriptions go there and not to the general win-back flow, so nobody gets both.
- Some flows will not enroll a customer again within a number of days of an earlier enrollment (the post-trial follow-up and the review request do). Do not work around it.

## Choosing a delay

1. **Name the job and the moment.** A welcome email is for the first session. A billing email is for the day the payment failed. A win-back email is for when the customer has had time to forget.
2. **Anchor on the date that matters.** A reminder about an end date is anchored on `expiration`, not on a number of hours after the start. On a trial of unknown length, the `expiration` anchor still lands right.
3. **Start from the starter delay.** Move it only for a reason you can state, and stay inside the clamps in `playbook.json`.
4. **Keep emails apart.** Do not send two emails from one customer's flows close together unless one is a deadline reminder. Guidance, not enforced: leave about a day between two emails in the same flow, except a reminder pair before an end date.
5. **Do not rush.** Contacting a customer too early can lower their response. That is one published retail study with mail to repeat buyers; it supports a floor on the delay, not a size of effect for app customers.
6. **Do not guess a send hour.** There is no verified evidence here for a best hour or weekday for app lifecycle email. Emails go out at the delay, whatever the hour.

## Rules per kind of email

- **Welcome:** soon after the trial starts, one first action, no sales pitch.
- **Trial ending:** states the end date, what happens if they do nothing, and how to cancel. Anchored on `expiration`. For a trial of a day or two, a lead of a day is not possible; shorten it. With `catchUp` on, a late enrollment still gets it.
- **Billing issue:** first email within a day, second after a few days. Service wording only, no promotion, no invented deadline. Do not send a last call when the access has already ended.
- **Trial or subscription win-back:** value first, an offer later, and only if the person says a real offer exists (with its link).
- **Auto-renew off:** turning it off rarely means unhappiness, so there is no email right after it. One check-in before access ends.
- **Review request:** after the customer has had real use, once, the same wording for everyone, nothing offered in return.

## Changing timing safely

1. `get_email` for the current delay, anchor and queued emails. Say what is queued.
2. Propose the new delay with the reason and the clamp it sits inside. If the person asked for a value outside the clamp, say so and ask.
3. `update_email_settings` changes the email's own settings; it does not need `confirm`, but tell the person the effect before you call it: queued sends keep their time.
4. A timing change cannot be A/B tested yet: timing suggestions offer `put_live` only. To learn whether it helped, publish the change and compare before and after with `get_performance`, and say that is not proof.
5. Verify with `get_email` and `list_rollouts`.

## Timing suggestions

- The optimizer writes timing suggestions from the app's own data: people who reached the flow's goal. For an enabled email that goes out a fixed time after an event, it counts how many of them reached the goal before the email went out. It suggests a shorter delay only when at least 30 people reached the goal and at least 40% of them did so before the email was sent. The evidence rows show the share, the number of people and the window.
- Win-back flows are excluded, because reaching the goal there says nothing about when to write. So are flows without a goal, emails timed against the end date, and emails that already go out very soon after the event.
- A timing suggestion offers `put_live` only. Without a test it applies itself only on Autopilot with `strong` evidence; otherwise a person decides. Queued sends keep their time.
- An agent can write a timing suggestion with `suggest_change` (confidence `early` or `moderate`). Take its figures from the app's data, name the source, and stay inside the clamps in `playbook.json`. A timing change that only reflects a hunch is `early`.
- A conversion in a flow shows when a person reached the goal, not why. A shorter delay reaches more people before they decide; it does not prove the email caused the goal. Say that.

## Not verified

- A best send hour or weekday for app lifecycle email.
- Any conversion lift from a specific delay, number of emails, or cadence.
- How long a payment retry or grace period lasts on any store: it is set by the store, so do not state a number to a customer.
