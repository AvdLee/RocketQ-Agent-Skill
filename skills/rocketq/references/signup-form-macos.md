# Email sign-up form on the Mac

What is specific to a Mac app, whether the screen is SwiftUI or AppKit: where the form goes, Return and Escape, the sandbox and text size. This file is vendor-neutral. The rules that hold everywhere are in `signup-form-rules.md`; the code is in `signup-form-swiftui.md` or `signup-form-appkit.md`.

Verification marks used below:

- **Verified**: checked against Apple's developer documentation or Human Interface Guidelines while writing this file.
- **Unverified**: not checked against an Apple source. Treat as general practice and confirm before relying on it.

## Where to put the form

- A sheet on macOS is modal: the parent window is dimmed and cannot be used until the sheet is dismissed (**Verified**). A sheet that asks for an email address therefore blocks the app until the person answers, which breaks the "never blocking" rule. If you use one, make "Not now" (Escape) as easy as "Continue", and only show it after a moment of value.
- Prefer a non-modal place: an inline card in the main window, a section in the Settings window, or a banner the person can dismiss. Keep a way to sign up later.
- HIG advises displaying only one sheet at a time (**Verified**). Do not stack this sheet on top of another one.
- If you offer both a "Done" and a "Cancel" button in a sheet, HIG says to pair Done with Cancel so the person has a way out (**Verified**). The SwiftUI sample names them "Continue" and "Not now" and offers both.

## Return and Escape

- Return should submit. HIG says to give the most likely button the primary role so it is the default button and responds to Return (**Verified**).
- Escape should cancel. A "Not now" or Cancel button answers it.
- People can use the keyboard alone through Full Keyboard Access. HIG says to let people navigate and interact with the app using only the keyboard (**Verified**). Check Tab moves between the field, the privacy link and the buttons.
- SwiftUI: `.keyboardShortcut(.defaultAction)` and `.cancelAction` (`signup-form-swiftui.md`). AppKit: the field's action runs on Return and `keyEquivalent` sets the default button (`signup-form-appkit.md`).

## Sandbox: the network entitlement

A sandboxed Mac app (required for the Mac App Store, **Unverified** here) cannot open outgoing connections unless it has the `com.apple.security.network.client` entitlement. Enable App Sandbox, then Network, Outgoing Connections (Client) in Xcode (**Verified**). Without it the submit always fails with a network error, and the form shows "We could not send that" even with a working connection. Check this first when the form fails on a Mac but works on iOS.

## Text size

There is no Dynamic Type on macOS, so there is no accessibility-size layout to test (**Verified**, HIG Typography). Use system text styles anyway so the form matches the rest of the system. If you make the sheet a fixed width, check that a long localized consent line wraps instead of being cut off. Whether the user can still scale text in other ways on macOS is **Unverified**.

## Mac additions to the audit

On top of the table in `signup-form-optimize.md`:

- [ ] Not a blocking sheet shown on launch or in the purchase flow; "Not now" works with Escape.
- [ ] Return submits, Escape cancels, a repeated submit is ignored while a request is in flight.
- [ ] Tab reaches every control; works with Full Keyboard Access and VoiceOver.
- [ ] No `.keyboardType` or `.textInputAutocapitalization` on the Mac target; `.textContentType(.emailAddress)` guarded for macOS 14 and later.
- [ ] A sandboxed app has the outgoing network entitlement.

## Not verified in this file

- That a sandboxed Mac app is required for the Mac App Store.
- Whether the App Privacy label rules differ for apps distributed outside the Mac App Store.
- Whether the user can scale text in other ways on macOS.
