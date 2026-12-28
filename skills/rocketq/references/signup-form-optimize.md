# Find and improve an existing email sign-up form

Start here whenever an app might already ask for an email address. Most apps do: a newsletter field, an onboarding step, a waitlist, an account screen. An existing form carries the app's design, copy and users' habits, so improve it in place. Do not replace it and do not build a second one.

This file is vendor-neutral except the last section. It decides what to read next and keeps the audit in one place:

- `signup-form-rules.md`: the rules, for every platform and framework.
- One framework file for the form's code: `signup-form-swiftui.md`, `signup-form-uikit.md` or `signup-form-appkit.md`.
- `signup-form-macos.md` as well when the form runs on a Mac.

Read only the files that match the form in front of you.

## 1. Find the form

Search the project before deciding anything:

- `emailAddress` (`.keyboardType(.emailAddress)`, `.textContentType(.emailAddress)`, `UITextContentType.emailAddress`, `NSTextContentType.emailAddress`)
- `TextField`, `UITextField` or `NSTextField` whose title, placeholder or variable mentions email
- `setEmail`, `attribution.setEmail`, and the names of any email or newsletter service the app already calls
- words in views and strings: `newsletter`, `subscribe`, `waitlist`, `notify me`, `stay in the loop`
- the validation helper the app already uses (`isValidEmail`, `looksLikeEmail`)

Read the whole screen: the field, the submit action, what happens on success and failure, and where the screen is shown from.

- **Found one:** go to step 2.
- **Found several:** list them and ask which one the integration should use. Do not wire all of them.
- **Found none:** there is no form to improve. Do not create one unless the person asked for one. If they did, read `signup-form-create.md`. Otherwise report where you looked and stop.
- **The form already sends addresses to another service:** report that. Do not remove that call; ask whether the new service should replace it or run next to it.

## 2. Identify the framework

Look at the file that holds the field.

| You see | Framework | Read |
| --- | --- | --- |
| `TextField`, `@State`, `View` | SwiftUI | `signup-form-swiftui.md` |
| `UITextField`, `UIViewController` | UIKit | `signup-form-uikit.md` |
| `NSTextField`, `NSViewController` | AppKit | `signup-form-appkit.md` |
| A `UIHostingController` or `NSHostingController` wrapping a SwiftUI view | SwiftUI (the hosting code is the app's business) | `signup-form-swiftui.md` |

Also read `signup-form-macos.md` if the target is macOS. An app can mix frameworks; audit each form against its own file.

## 3. Audit it

Check each row against the code. The right column says where the rule and its Apple verification live.

| Check | What good looks like | Detail |
| --- | --- | --- |
| Timing and placement | Asked after a first moment of value; not on first launch, not on the paywall or in the purchase flow. On a Mac, not a blocking sheet. | `signup-form-rules.md`, "Where and when to ask"; `signup-form-macos.md`, "Where to put the form" |
| Skippable, never gating | A "Not now" of equal weight; no feature, purchase or screen waits for the address; a skipped form is not asked again on every launch | `signup-form-rules.md`, "Where and when to ask" |
| Fields | The address is the only required field. An optional field the app already has (for example a first name) stays: do not remove it. Do not add fields; a password never belongs here | same |
| Text field configuration | Email keyboard and content type, no autocapitalization, no autocorrect, a return key label that matches what return does, focus controlled | the framework file, "The text field modifiers" or "The text field" |
| Visible label | A label next to the field, not only a placeholder | `signup-form-rules.md`, "Accessibility" |
| Validation | Trimmed; lenient shape check; no strict pattern; no domain lookup; typed text kept after any error; a network failure is not a validation failure | `signup-form-rules.md`, "Validation" |
| Errors | Text next to the field with what to do, not colour alone, and announced | `signup-form-rules.md`, "Accessibility"; the framework file, "Accessibility APIs" |
| Consent line | One clear line about what will be sent, in normal type size, with a privacy policy link; nothing pre-ticked; the exact string is what gets stored | `signup-form-rules.md`, "Consent line" |
| Pending state | After submit it says "Check your inbox", names the address, offers "Use another address", never claims "subscribed" | `signup-form-rules.md`, "Double opt-in" |
| Accessibility | Labels, Dynamic Type (not on Mac), VoiceOver order, keyboard-only use (Mac) | `signup-form-rules.md`, "Accessibility", and the framework file |
| Mac behaviour | Return submits, Escape cancels, outgoing network entitlement if sandboxed | `signup-form-macos.md`, "Mac additions to the audit" |
| App Store privacy label | Contact Info, Email Address declared with the right purposes | `signup-form-rules.md`, "App Store privacy label" |

Mark each row **ok**, **fix** or **not applicable**, with the file and line.

## 4. What you change, and when

Change the smallest amount that works, in the app's own style and components. Keep its copy, layout, colours and naming unless a row above requires otherwise.

- **Always, as part of wiring the integration call.** These three are needed for the call to be correct, so make them even when only asked to integrate an SDK:
  - the call happens after submit and never blocks or traps the person;
  - the address is not required to use the app;
  - a consent line is shown next to the field, and the stored consent text is that exact string. If the form shows none, add one.
- **Everything else is a suggestion.** Apply it when the person asked to improve, review or optimize the form. When they only asked to add the SDK, leave the code alone and list the findings in your report, so they can say yes to the ones they want.
- Do not restyle, move or rename screens. Do not change navigation, state management or networking.
- Do not make the form more prominent, add new triggers or add a second ask. Timing changes are a suggestion even when the person asked for optimization, because they change how the app feels.

## 5. Call into the integration from the existing flow

The existing submit path is the integration point. Do not add a parallel path.

- Put the integration call where the form already hands the address on, after validation and trimming.
- If that place already called `setEmail` or another service, replace it as the integration's own instructions say.
- Keep the success state the form already has, then bring it in line with the "Pending state" row: the address is not active until the confirmation link is opened.
- If the form had no failure path, add the smallest one: keep the text, say it failed, let the person retry or skip.

## 6. Report

Say what you found, in this order:

1. The form: file, framework, how it is reached, what it collects.
2. What you changed, with files.
3. What you found and did not change, as a short list the person can accept or decline.
4. What you verified: "it compiles" and "the confirmation link was opened" are different claims.

## With RocketQ

The integration call is `RocketQ.shared.collect(email:consentText:source:)`, placed at step 5. `consentText` is the exact consent line the form shows, and `source` is a short fixed name of the place, such as `onboarding`. The `setEmail` call it replaces, the stop rule when no form exists, and the Debug validation are in `integrate-sdk.md`. RocketQ sends the confirmation email, so the "Check your inbox" state is correct for it.
