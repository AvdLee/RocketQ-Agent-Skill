# Liquid in RocketQ emails

Subjects, preview text and email text can personalize with a small Liquid subset. It is not full Liquid. Use only what is on this page.

## The only syntax

```
{{ variable }}
{{ variable | filter }}
{{ variable | filter: "text" | filter: other_variable }}
```

Nothing else is supported. In particular:

- **No tags.** `{% if %}`, `{% for %}`, `{% assign %}` and the like are not evaluated. The renderer only replaces `{{ ... }}`, so a tag would stay in the email as plain text. Lint checks `{{ }}` only and does not flag tags. Never write one. Check with `preview_email`.
- **No conditions or loops.** Handle "name missing" with the `default` filter, not an `if`.
- **No other filters.** `truncate`, `date`, `replace`, `split`, `append` and the like are ignored (lint warns "Unknown filter ... is ignored"). Do not rely on them.
- **No math or string joining.** Put words around a variable instead.

## Variables

| Variable | Value |
| --- | --- |
| `first_name` | The customer's first name; empty when unknown. Always give it a fallback. |
| `email` | The customer's address. Use only with `url_encode` inside a link. |
| `app_name` | The app's name. |
| `sender_name` | The sender's name. |
| `expires_on` | The trial or subscription end date, written like "January 5, 2027". "soon" when no date is known. Meant for emails anchored on the end date. |
| `confirm_url` | Only set in sign-up confirmation emails. Do not use it in lifecycle copy (using it elsewhere is Unverified). |
| the app's parameters | `{{ intro }}`, `{{ signature }}`, `{{ name_fallback }}` and any the app added, such as `{{ author }}`. `list_parameters` shows them. |

A `subscriber.` prefix is accepted (`subscriber.first_name`). Names are not case sensitive.

An unknown variable renders as nothing and lint reports it as an **error**, so a misspelling blocks publishing. Read the variable names from `list_parameters` and this table, not from memory.

## Filters

| Filter | Does |
| --- | --- |
| `strip` | Trims spaces at both ends. |
| `default: "text"` or `default: variable` | Uses the text, or the other variable's value, when the value is empty. |
| `capitalize` | Upper-cases the first letter only. |
| `upcase`, `downcase` | Changes the case of the whole value. |
| `url_encode` | Makes the value safe inside a link. |

Filters chain left to right: `{{ first_name | strip | default: name_fallback }}`. The argument is a quoted text or the name of a variable.

## Patterns that work

- Greeting: use `{{ intro }}`. If you must write it out: `Hi {{ first_name | default: name_fallback }},`. Never `Hi {{ first_name }},`, which gives "Hi ," for a customer without a name.
- A subject that works without a name: `Your {{ app_name }} trial ends tomorrow`.
- A date: `Your access ends on {{ expires_on }}.`
- A link with the address: `https://example.com/preferences?email={{ email | url_encode }}`.
- Sign-off: `{{ signature }}`.

## Parameters

- A parameter is a named text the app keeps once and its emails use through `{{ name }}`. Use a parameter instead of copying the same words into several emails.
- A value is written like an email paragraph: `**bold**`, `_italic_`, `[label](https://...)`, line breaks kept. It may use built-in variables and other parameters.
- A parameter's value is filled in once; what a customer's name puts into it is never read as Liquid again. A parameter that uses itself renders as nothing at the loop.
- A parameter cannot be named like a built-in variable or `subscriber`. Names use lowercase letters, digits and underscores, and start with a letter.
- `set_parameter` is live at once for every email that uses it, queued emails included, and is not versioned. Preview first, then confirm.

## Check before you publish

1. `lint_version`: fix every error (unbalanced `{{ }}`, unknown variable).
2. `preview_email`: read the rendered subject, greeting and links as the customer sees them. The rendered subject is also the one to measure for length.
3. Look for leftover `{%`, `{{` or `}}` in the preview. If any appear, the copy used syntax that is not supported.
