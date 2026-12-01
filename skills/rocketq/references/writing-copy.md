# Writing email copy

Read this before you write or rewrite a subject, preview text or body. Numbers here are also in `playbook.json`. Lint enforces the rules marked **lint**; everything else is guidance you can weigh.

## Decide first

1. What event set this email off, and what should the customer do next? One job, one action.
2. What does the customer already know? Do not repeat it.
3. Which words are shared across emails (greeting, sign-off)? Those are parameters, not copy. Check `list_parameters`.
4. What do the current live version and `get_performance` say? Change what the data points at.

## Subject

- State the event or the benefit in plain words: "Your {{ app_name }} trial ends tomorrow". Say what the email is about.
- Aim for 40 to 60 characters, and keep it short enough to read on a phone. **lint** warns past 100. Its message says inboxes cut a subject off around 60; how much shows differs per mail app and screen (Unverified as a rule).
- Count the written text, including `{{ }}` tags, the way lint does. Check the rendered subject with `preview_email` too: `{{ app_name }}` becomes the app's name.
- It must work without a first name.
- Never fake a thread (`Re:`, `Fwd:`), never use ALL CAPS words for urgency, never promise something the email does not deliver.
- Prefer sentence case, no exclamation marks, at most one emoji and only if the app already uses them.

## Preview text

- Write it. **lint** warns when it is empty, and then inboxes show the first words of the email instead.
- Aim for 90 to 130 characters. **lint** warns past 150 and says most inboxes show about 90 to 140 (Unverified as a rule).
- Add information the subject lacks. Do not repeat the subject.

## Body

- One idea, one main call to action. A second ask belongs in an invitation to reply, not in a second button.
- Open with `{{ intro }}`, then the point in the first two sentences.
- Short paragraphs. One or two sentences each is normal for email. Prefer concrete steps ("Open Settings, switch on X") over claims.
- Plain text emails (layout `plain`) read as personal mail. They show only paragraphs and the sign-off: **lint** warns when a button, callout, numbered steps, text after the button, or images are set, because they would not be shown. Put links inline in the paragraphs.
- Close with `{{ signature }}`. Invite a reply only if someone reads the replies.
- Length: say it in as few words as the job allows. A reminder or billing email is shorter than a teaching email. These are tastes, not limits (Unverified as benchmarks).

## Voice

- First person from the sender, second person to the reader. Avoid "we" for a one-person app.
- Direct and specific, with one real reason for each opinion. Admit limits.
- Prefer plain words over hype ("unlock", "seamless", "game-changer", "take it to the next level"). This is taste; rewrite when you see them.
- **lint** warns on an em dash. Use a comma, a colon or a new sentence.
- Do not copy another app's voice. If the person gave a sample of their writing, match its sentence length and warmth, not its topics.

## Claims and offers

- Never invent a number, a testimonial, a discount, a deadline or a comparison. Use only facts the person gave you or that are visible in the app's own pages.
- Never promise a result of the email ("you will save two hours") unless the person supplied the figure and its source.
- A discount, offer or deadline goes in only when the person says it exists and gave the link. Never state one from memory.
- Ask the person to confirm any factual sentence you could not check. List those sentences when you hand over the draft.
- A review request uses the same wording for everyone and offers nothing in return. Whether a given incentive breaks a store's rules is Unverified here; do not add one.

## Links

- **lint** errors on a link that is not https, and warns on `http:`. Use https links only.
- One main link. A few supporting links are fine; each one competes for the click.
- Do not wrap or rewrite the unsubscribe link. RocketQ adds it.
- Subscription and billing emails link to the page where the customer manages their subscription. Use the link in the starter copy; do not invent one.
- Never put the only call to action inside an image. Add alt text to every image (**lint** warns when it is missing).

## After you write

1. `lint_version`. Fix every error. Weigh every warning and say which ones you kept and why.
2. `preview_email`. Read it as the customer.
3. `diff_versions` against the live version. Show the person.
4. Publish through the safe edit loop in `references/mcp-tools.md`. Do not put new copy live without the person having seen the preview.

## What lint enforces

Errors block publishing. Warnings do not.

| Level | Rule |
| --- | --- |
| Error | The subject is empty. |
| Error | The email has no text. |
| Error | `{{ }}` is unbalanced, or a variable (also one after a filter) is unknown. |
| Error | A link is not a valid https link (other schemes are refused). |
| Error | The email renders empty or does not render. |
| Warning | The subject is longer than 100 characters. |
| Warning | The preview text is empty or longer than 150 characters. |
| Warning | An unknown filter, which is ignored. |
| Warning | An em dash. |
| Warning | An `http:` link. |
| Warning | No link in a themed email. |
| Warning | In a plain email, a button, callout, steps, text after the button, or images that will not show. |
| Warning | In a block email, an image without alt text and other block rules (the lint result lists them). |

Lint does not check tone, claims, spelling or whether the email makes sense. That is your job.
