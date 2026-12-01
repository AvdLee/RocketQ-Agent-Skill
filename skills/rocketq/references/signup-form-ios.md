# Email sign-up form in an iOS app

Best practices for asking a customer for an email address inside an iOS app. This file is vendor-neutral. The only RocketQ-specific part is the last section.

Verification marks used below:

- **Verified**: checked against Apple's developer documentation or Human Interface Guidelines while writing this file.
- **Unverified**: not checked against an Apple source. Treat as general practice and confirm before relying on it.

## When to read this

- The app has no email form and the user asked for one.
- The app has a form and you are reviewing it.
- You are about to write `TextField` code for an email address.

If the app has no form and the user did not ask for one, do not add one. See the stop rule in `integrate-sdk.md`.

## Where and when to ask

- Ask after the first moment of value (the first finished task, the first export, the first successful result), not on first launch. People who have not seen the app work have no reason to hand over an address.
- Make it skippable with a button of the same visual weight as the submit button. "Not now" is better than a small hidden close icon.
- Never gate the app, a feature, or a purchase on the address. App Review Guideline 5.1.1(v) says apps may not require users to enter personal information to function unless it is directly relevant to the core functionality (**Verified**). A marketing or lifecycle email list is not core functionality.
- Do not ask on the paywall or inside the purchase flow. A form there competes with the purchase.
- If the person skips, remember it and do not ask on every launch. Asking again once, at a later value moment, is reasonable. Keep a way to sign up later (settings or an "About" screen).
- Ask for the address only. No name, no password, no extra fields. Every field lowers completion.
- A text field is the right control here, because an address cannot be picked from a list. HIG says to present a text field only when necessary (**Verified**), so do not add more of them.

## The text field in SwiftUI

A complete form. It keeps the typed text on failure, never blocks the app, and passes the exact consent text it shows to the code that stores it.

```swift
import SwiftUI

struct EmailSignupForm: View {
    enum Phase: Equatable {
        case entering
        case sending
        case checkYourInbox(address: String)
    }

    /// The exact line shown next to the field. Store it with the address as the record of what the person agreed to.
    let consentText: String
    let privacyPolicyURL: URL
    /// Sends the address and the consent text to the backend. Throws when the request fails.
    let submit: (_ email: String, _ consentText: String) async throws -> Void
    /// Called for "Not now" and when the person is done.
    let finish: () -> Void

    @State private var email = ""
    @State private var phase: Phase = .entering
    @State private var errorMessage: String?
    @FocusState private var emailIsFocused: Bool

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            switch phase {
            case .checkYourInbox(let address):
                confirmation(address: address)
            case .entering, .sending:
                entry
            }
        }
        .padding()
    }

    private var entry: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Get tips and reminders by email")
                .font(.headline)

            Text("Email address")
                .font(.subheadline)

            TextField("Email address", text: $email, prompt: Text("name@example.com"))
                .keyboardType(.emailAddress)
                .textContentType(.emailAddress)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .submitLabel(.continue)
                .focused($emailIsFocused)
                .onSubmit { Task { await send() } }
                .textFieldStyle(.roundedBorder)
                .disabled(phase == .sending)

            if let errorMessage {
                Label(errorMessage, systemImage: "exclamationmark.triangle")
                    .font(.footnote)
                    .foregroundStyle(.red)
            }

            Text(consentText)
                .font(.footnote)
            Link("Privacy policy", destination: privacyPolicyURL)
                .font(.footnote)

            HStack {
                Button("Not now", action: finish)
                    .buttonStyle(.bordered)
                Button("Continue") { Task { await send() } }
                    .buttonStyle(.borderedProminent)
                    .disabled(phase == .sending)
            }
        }
    }

    private func confirmation(address: String) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Check your inbox")
                .font(.headline)
            Text("We sent a confirmation link to \(address). You will not get any email until you tap it.")
            HStack {
                Button("Use another address") {
                    phase = .entering
                    emailIsFocused = true
                }
                .buttonStyle(.bordered)
                Button("Done", action: finish)
                    .buttonStyle(.borderedProminent)
            }
        }
    }

    private func send() async {
        let address = email.trimmingCharacters(in: .whitespacesAndNewlines)
        guard address.looksLikeEmailAddress else {
            errorMessage = "That does not look like an email address. Check it and try again."
            return
        }
        errorMessage = nil
        phase = .sending
        do {
            try await submit(address, consentText)
            phase = .checkYourInbox(address: address)
        } catch {
            phase = .entering
            errorMessage = "We could not send that. Check your connection and try again."
        }
    }
}

extension String {
    /// Lenient on purpose: text, one "@", then a domain with a dot and no spaces.
    /// The server and the confirmation email decide whether the address is real.
    var looksLikeEmailAddress: Bool {
        guard !contains(where: \.isWhitespace),
              let at = firstIndex(of: "@"), at != startIndex else { return false }
        let domain = self[index(after: at)...]
        return !domain.contains("@") && domain.contains(".") && !domain.hasPrefix(".") && !domain.hasSuffix(".")
    }
}
```

### What each modifier does

| Modifier | Why it is on the field | Status |
| --- | --- | --- |
| `.keyboardType(.emailAddress)` | Shows the keyboard with `@` and `.` up front. It does not enforce a valid format; Apple's own page overstates this, so validate separately. iOS 13+. | **Verified** (`View.keyboardType(_:)`, `UIKeyboardType.emailAddress`) |
| `.textContentType(.emailAddress)` | Tells the system the field holds an email address, so it can offer the person's addresses as QuickType suggestions and fill them. iOS 13+ for the SwiftUI modifier, `UITextContentType.emailAddress` iOS 10+. | **Verified** that the modifier and the value exist. The wording about QuickType suggestions is **Unverified**; Apple's text says the system can improve keyboards, corrections and integration with other text input features. |
| `.textInputAutocapitalization(.never)` | Stops the keyboard from capitalising the first letter. The default is `.sentences`. iOS 15+. | **Verified** |
| `.autocorrectionDisabled()` | Stops autocorrect from rewriting an address. Takes a `Bool` that defaults to `true`. iOS 13+. | **Verified** |
| `.submitLabel(.continue)` | Sets the return key label. Available labels: `continue`, `done`, `go`, `join`, `next`, `return`, `route`, `search`, `send`. iOS 15+. | **Verified** |
| `@FocusState` with `.focused($emailIsFocused)` | Reads and sets which field has focus, so you can move focus back after an error or after "Use another address". iOS 15+. | **Verified** |
| `.onSubmit { ... }` | Runs when the person presses the return key in the field. iOS 15+. | **Verified** |

Pick the submit label by what return does: `.next` when another field follows, `.continue`, `.go`, `.send` or `.join` when return submits, `.done` when it only dismisses the keyboard.

Other points:

- Give the field a title (the first argument) and also show a visible label. The placeholder (`prompt:`) disappears while typing; HIG says to add a separate label that reminds people of the field's purpose (**Verified**). `TextField(_:text:prompt:)` is verified for the `LocalizedStringResource` overload on iOS 16+; whether the `LocalizedStringKey` overload is available on iOS 15 is **Unverified**.
- Do not use `SecureField`. An email address is not a secret.
- Turn off autocapitalization and autocorrection only on this field. Do not set them for the whole form.
- Dismiss the keyboard on scroll with `.scrollDismissesKeyboard(.interactively)` when the form sits in a `ScrollView` or `Form` (iOS 16+). **Verified** that the modifier and `ScrollDismissesKeyboardMode` exist; the `.interactively` case name is **Unverified**.
- Do not call `emailIsFocused = true` on appear when the screen has other content the person has not read yet. Focus the field only when the screen exists to ask for the address.

## Validation: lenient, never a gate

- Trim whitespace before sending. Pasted and autofilled addresses often have a trailing space.
- Check only for the shape `text@text.text` with no spaces. Do not write a strict RFC 5322 regular expression. Valid addresses exist that strict patterns reject, and a rejected real address is a lost customer.
- Do not check whether the domain exists or whether the mailbox exists. The confirmation email is the real validation: if the link is never tapped, the address is not used.
- Validate when the person submits. For a single field this is the right moment; HIG says an email address is best validated when people move to another field, which for one field means when they press return or the button (**Verified**).
- Show the error next to the field in text, not by colour alone. HIG says to convey information with more than colour alone (**Verified**). Say what to do: "That does not look like an email address. Check it and try again."
- Keep the typed text after any error. Never clear the field.
- A network failure is not a validation failure. Say that the request failed, keep the text, and let the person try again or skip.
- The form must never block the app. The person can always press "Not now", and a failed request must not trap them.

## Consent line

Put one clear line next to the field, above or below it, in the same type size as the rest of the form text (not fine print):

> Email me tips and reminders about my account and trial. Unsubscribe anytime.

- Say what you will send and, if it is not obvious, who it is from. Use the specific purpose ("reminders about my trial"), not "offers and updates".
- Link to the privacy policy next to it. Apple requires a privacy policy link in the app in an easily accessible manner (**Verified**, Guideline 5.1.1(i)).
- Never pre-tick a box or tick it for the person. If you use a toggle, it starts off. For a single-purpose form, pressing the submit button next to the consent line is the consent.
- Store the exact consent text and the time with the address. Show the same string you store.
- Keep transactional messages (receipts, the confirmation link itself) separate from marketing consent.
- Legal requirements (GDPR, ePrivacy, CAN-SPAM and others) differ by where your customers live. This file is not legal advice. **Unverified** against any legal source.

## Double opt-in: show the pending state

With double opt-in the address is not active until the person clicks a link in a confirmation email.

- After a successful submit, replace the form with a "Check your inbox" state. Name the address you sent to so a typo is easy to spot, and say that nothing will be sent until the link is tapped.
- Offer "Use another address" to fix a typo. Offer "Done" to leave.
- Do not show "You are subscribed" before the link is tapped.
- If you offer "Resend", rate-limit it in the UI (a cooldown) and let the backend refuse repeats.
- Do not poll in a loop or block the app while waiting. If you want to reflect the state later, check once when the app returns to the foreground.
- Remember that a confirmation was requested, so the app does not show the form again on the next launch.
- Mail scanners can open links in confirmation emails. Prefer a confirmation page with a button the person presses, or a system that handles this, over a link that confirms on any request.

## Accessibility

- **Labels.** Every field has a visible label and a title that VoiceOver reads. Use `accessibilityLabel(_:)` only when the visible text does not describe the control, for example an icon button; Apple's guidance is not to repeat the control type ("Play", not "Play button") (**Verified**).
- **Voice Control and Full Keyboard Access.** If the spoken name differs from the visible text, add `accessibilityInputLabels(_:)` with alternatives in order of importance (**Verified**, iOS 14+).
- **Dynamic Type.** Use system text styles (`.headline`, `.footnote`) and no fixed heights. HIG says to support text enlarged by at least 200 percent (**Verified**). Check the form at the largest accessibility size. If the two buttons do not fit side by side, stack them: `ViewThatFits` (iOS 16+, **Verified**) can choose between an `HStack` and a `VStack`. For previews, `dynamicTypeSize(_:)` sets a size (**Verified**).
- **Errors.** Post an announcement when an error appears so VoiceOver users hear it: `AccessibilityNotification.Announcement("...").post()` (iOS 17+, **Verified**). The UIKit equivalent is `UIAccessibility.post(notification: .announcement, argument: ...)` (**Verified**). Moving VoiceOver focus to the error with `@AccessibilityFocusState` and `.accessibilityFocused(_:)` is also possible (**Verified** that both exist).
- **Colour.** Do not rely on red alone. The sample pairs the message with an icon and text.
- **Touch targets.** Buttons should be at least 44 by 44 points. **Unverified** in this pass; confirm in the HIG.
- Test with VoiceOver on a device or simulator: the field, the consent line, the privacy link, both buttons and the error must each be reachable and read in a sensible order.

## UIKit equivalents

For a `UITextField` (**Verified** unless noted):

```swift
let emailField = UITextField()
emailField.placeholder = "name@example.com"
emailField.keyboardType = .emailAddress                    // UIKeyboardType.emailAddress
emailField.textContentType = .emailAddress                 // UITextContentType.emailAddress, iOS 10+
emailField.autocapitalizationType = .none                  // UITextAutocapitalizationType
emailField.autocorrectionType = .no                        // UITextAutocorrectionType
emailField.spellCheckingType = .no                         // optional; Unverified here
emailField.returnKeyType = .continue                       // UIReturnKeyType.continue, iOS 9+
emailField.clearButtonMode = .whileEditing                 // optional
emailField.font = .preferredFont(forTextStyle: .body)
emailField.adjustsFontForContentSizeCategory = true        // iOS 10+
emailField.accessibilityLabel = "Email address"            // when no visible label is associated
emailField.delegate = self
```

- Return key: implement `textFieldShouldReturn(_:)` in `UITextFieldDelegate`, submit there, and call `resignFirstResponder()` to dismiss the keyboard (**Verified**).
- Focus: `becomeFirstResponder()` shows the keyboard, `resignFirstResponder()` dismisses it (**Verified**, from the `UITextField` documentation).
- Custom fonts: scale them with `UIFontMetrics` and `adjustsFontForContentSizeCategory` (**Verified**).
- Keep the keyboard from covering the consent line and buttons. `UITextField` documents that the keyboard can obscure the interface and that you should respond to keyboard notifications (**Verified**).
- To use SwiftUI from a UIKit app, host the form above in a `UIHostingController`. This is usually less work than rebuilding it.

## App Store privacy label

Collecting an email address means declaring it in App Store Connect under App Privacy. Apple's [App privacy details](https://developer.apple.com/app-store/app-privacy-details/) page lists the data type (**Verified**):

- Data type: **Contact Info, Email Address**.
- Purpose: pick the ones that apply. Sending marketing communications directly to your users is **Developer's Advertising or Marketing**. Using the address to sign people in or to run a feature is **App Functionality**. Using it for product emails is usually Developer's Advertising or Marketing; if you also use it to measure behaviour, add **Analytics**.
- Linked to the user: an email address identifies a person, so declare it as linked to the user.
- Tracking: only if the address is combined with third-party data for advertising or measurement, or shared with a data broker. Sending your own lifecycle emails is not tracking by itself.
- Optional-disclosure exemptions are narrow (infrequent, not part of core functionality, optional, and not used for marketing). A form that feeds a marketing or lifecycle list does not qualify, because the data is used for your own marketing purposes (**Verified** from the criteria on that page). Disclose it.
- Third-party code you add (an SDK, an email service) counts: data its code collects must be disclosed too (**Verified**, "third-party partners").
- The privacy policy must say what you collect, how, and all uses, and describe retention, deletion and how to revoke consent (**Verified**, Guideline 5.1.1(i)). Provide an easy way to withdraw consent, which an unsubscribe link in every email satisfies for email (the guideline requires an accessible way to withdraw; that an unsubscribe link satisfies it is **Unverified** as a legal statement).
- Update the label before the app version that adds the form goes to review.

## Checklist

- [ ] Asked after a value moment, skippable, never blocking.
- [ ] `.keyboardType(.emailAddress)`, `.textContentType(.emailAddress)`, `.textInputAutocapitalization(.never)`, `.autocorrectionDisabled()`, `.submitLabel(...)` on the field; `@FocusState` for focus.
- [ ] Visible label plus placeholder; the error is text, not only colour.
- [ ] Input trimmed and checked leniently; typed text kept on any error.
- [ ] A clear consent line and a privacy policy link next to the field; the shown text is the stored text.
- [ ] Double opt-in shows "Check your inbox" and does not claim "subscribed".
- [ ] Works at the largest Dynamic Type size and with VoiceOver.
- [ ] App Privacy label lists Contact Info, Email Address with the right purposes.

## Not verified in this file

- Legal requirements for consent and unsubscribe in any region.
- The `LocalizedStringKey` overload of `TextField(_:text:prompt:)` on iOS 15.
- The `.interactively` case of `ScrollDismissesKeyboardMode`.
- `UITextField.spellCheckingType` behaviour for email fields.
- The 44-point minimum touch target.
- That QuickType suggests the person's addresses for `.emailAddress`.
- That an unsubscribe link satisfies the "easy way to withdraw consent" wording of Guideline 5.1.1(ii).

## With RocketQ

If the app sends lifecycle email through RocketQ, this form is the place that calls `RocketQ.shared.collect(email:consentText:)` after the person submits, passing the consent line shown next to the field. RocketQ then sends the confirmation email (double opt-in) and stores the address. The form code above stays the same; only the `submit` closure calls the SDK. Wiring steps are in `integrate-sdk.md`.
