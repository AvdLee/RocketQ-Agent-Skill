# Create an email sign-up form

Read this only when two things are true: `signup-form-optimize.md` step 1 found no form in the app, and the person asked for one. Adding a form changes the app's design, its App Store privacy answers and its review risk, so the person decides. Never start here on your own.

This file is vendor-neutral.

## Steps

1. **Confirm the search was done.** If you have not searched the project the way `signup-form-optimize.md` describes, do that first. A form named "newsletter" or "waitlist" counts as a form.
2. **Choose where it goes.** Follow "Where and when to ask" in `signup-form-rules.md`: after a first moment of value, skippable, never gating, not on the paywall. On a Mac also read "Where to put the form" in `signup-form-macos.md`. If the person did not say where, propose one place and ask. Do not add a screen to the launch path.
3. **Match the app's UI framework.** Use what the app already uses for its screens, not what is easiest for you.

   | The app's screens are | Start from |
   | --- | --- |
   | SwiftUI (iOS, iPadOS, macOS) | "A complete form" in `signup-form-swiftui.md` |
   | UIKit | "The text field" in `signup-form-uikit.md`; or host the SwiftUI form in a `UIHostingController` if the app already mixes SwiftUI |
   | AppKit | "The text field" in `signup-form-appkit.md`, plus `signup-form-macos.md`; or host the SwiftUI form in an `NSHostingController` if the app already mixes SwiftUI |

   The SwiftUI sample already includes a skip button, lenient validation, a consent line with a privacy link, and the "Check your inbox" state. The UIKit and AppKit files show the field; build the rest from the rules in `signup-form-rules.md`.
4. **Fit it to the app.** Use the app's own components, spacing, colours, fonts and copy tone instead of the sample's defaults. Keep what the sample does for correctness: the field configuration, the stored consent string, keeping typed text on error, never blocking.
5. **Run the audit.** Go through the table in `signup-form-optimize.md` step 3 on what you wrote and fix every row. This replaces a separate checklist, so the rules live in one place.
6. **Wire the integration call** at the form's submit, as `signup-form-optimize.md` step 5 describes. The sample's `submit` closure is the integration point.
7. **Tell the person about the privacy label.** The new form means the App Store privacy label must list Contact Info, Email Address before the next review (`signup-form-rules.md`, "App Store privacy label").

## What not to do

- Do not add fields beyond the address.
- Do not make the form appear on first launch or in the purchase flow.
- Do not ship it without a consent line and a privacy policy link. If the app has no privacy policy URL, ask for it.
