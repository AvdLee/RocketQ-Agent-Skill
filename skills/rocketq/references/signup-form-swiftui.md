# Email sign-up form in SwiftUI

The email field, a complete form and the SwiftUI accessibility APIs, for iOS, iPadOS and macOS. This file is vendor-neutral. The rules behind the code (timing, validation, consent, double opt-in, privacy label) are in `signup-form-rules.md`. Read `signup-form-macos.md` as well when the app has a Mac target.

Verification marks used below:

- **Verified**: checked against Apple's developer documentation or Human Interface Guidelines while writing this file.
- **Unverified**: not checked against an Apple source. Treat as general practice and confirm before relying on it.

## The text field modifiers

| Modifier | What it does | iOS | macOS | Status |
| --- | --- | --- | --- | --- |
| `.keyboardType(.emailAddress)` | Shows the keyboard with `@` and `.` up front. It does not enforce a valid format; Apple's own page overstates this, so validate separately. | iOS 13+ | Not available. A Mac has a hardware keyboard. | **Verified** (`View.keyboardType(_:)`, `UIKeyboardType.emailAddress`; no macOS availability listed) |
| `.textContentType(.emailAddress)` | Tells the system the field holds an email address. On macOS the system uses it to offer suggestions while the person types. | iOS 13+ (`UITextContentType.emailAddress` iOS 10+) | Modifier macOS 11+; the `NSTextContentType.emailAddress` value is macOS 14+ | **Verified** that the modifier and value exist. The wording about QuickType suggestions on iOS is **Unverified**; Apple's text says the system can improve keyboards, corrections and integration with other text input features. |
| `.textInputAutocapitalization(.never)` | Stops the keyboard from capitalising the first letter. The default is `.sentences`. | iOS 15+ | Not available. | **Verified** |
| `.autocorrectionDisabled()` | Stops autocorrect from rewriting an address. Takes a `Bool` that defaults to `true`. | iOS 13+ | macOS 10.15+ | **Verified** that it exists. Whether the Mac text system autocorrects a single-line field is **Unverified**; keep the modifier, it is harmless. |
| `.submitLabel(.continue)` | Sets the return key label. Labels: `continue`, `done`, `go`, `join`, `next`, `return`, `route`, `search`, `send`. | iOS 15+ | macOS 12+ exists; there is no on-screen return key | **Verified** that it exists. "No visible effect on the Mac" is **Unverified**; leave it out of a Mac-only form. |
| `@FocusState` with `.focused($emailIsFocused)` | Reads and sets which field has focus, so you can move focus back after an error or after "Use another address". | iOS 15+ | macOS 12+ | **Verified** |
| `.onSubmit { ... }` | Runs when the person presses the return key in the field. | iOS 15+ | macOS 12+ | **Verified** |

Pick the submit label by what return does: `.next` when another field follows, `.continue`, `.go`, `.send` or `.join` when return submits, `.done` when it only dismisses the keyboard.

For a form that ships on both platforms, share the view and wrap the iOS-only modifiers in `#if os(iOS)`, as the sample does. `.textContentType(.emailAddress)` needs macOS 14 on the Mac: to support macOS 12 or 13, remove it or put it behind `#available(macOS 14, *)` (**Verified**).

## A complete form

It keeps the typed text on failure, never blocks the app, ignores a repeated submit, and passes the exact consent text it shows to the code that stores it. `looksLikeEmailAddress` is the helper in `signup-form-rules.md`.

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
        #if os(macOS)
        .frame(width: 420)
        #endif
    }

    private var entry: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Get tips and reminders by email")
                .font(.headline)

            Text("Email address")
                .font(.subheadline)

            TextField("Email address", text: $email, prompt: Text("name@example.com"))
                .textContentType(.emailAddress)
                .autocorrectionDisabled()
                .focused($emailIsFocused)
                .onSubmit { Task { await send() } }
                .disabled(phase == .sending)
                #if os(iOS)
                .keyboardType(.emailAddress)
                .textInputAutocapitalization(.never)
                .submitLabel(.continue)
                .textFieldStyle(.roundedBorder)
                #else
                .onAppear { emailIsFocused = true }
                #endif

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
                #if os(macOS)
                Spacer()
                #endif
                Button("Not now", role: .cancel, action: finish)
                    .keyboardShortcut(.cancelAction)
                    #if os(iOS)
                    .buttonStyle(.bordered)
                    #endif
                Button("Continue") { Task { await send() } }
                    .keyboardShortcut(.defaultAction)
                    .disabled(phase == .sending)
                    #if os(iOS)
                    .buttonStyle(.borderedProminent)
                    #endif
            }
        }
    }

    private func confirmation(address: String) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Check your inbox")
                .font(.headline)
            Text("We sent a confirmation link to \(address). You will not get any email until you tap it.")
            HStack {
                #if os(macOS)
                Spacer()
                #endif
                Button("Use another address") {
                    phase = .entering
                    emailIsFocused = true
                }
                #if os(iOS)
                .buttonStyle(.bordered)
                #endif
                Button("Done", action: finish)
                    .keyboardShortcut(.defaultAction)
                    #if os(iOS)
                    .buttonStyle(.borderedProminent)
                    #endif
            }
        }
    }

    private func send() async {
        guard phase == .entering else { return }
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
```

Notes on the sample:

- The platform branches are small on purpose. Remove the `#if` blocks for the platform you do not ship.
- On macOS the default text field style is the recommended one for the platform and context (**Verified**), so the sample sets no style there. Apple's documentation marks `.roundedBorder` as deprecated at 27.3 and points to `textFieldStyle(.bordered)` with `textInputBorderShape(.roundedRectangle)` (**Verified**). The iOS branch still uses `.roundedBorder`; switch to the replacement when your deployment target allows it.
- Give the field a title (the first argument) and also show a visible label. The placeholder (`prompt:`) disappears while typing; HIG says to add a separate label that reminds people of the field's purpose (**Verified**). `TextField(_:text:prompt:)` is verified for the `LocalizedStringResource` overload on iOS 16+; whether the `LocalizedStringKey` overload is available on iOS 15 is **Unverified**.
- Do not use `SecureField`. An email address is not a secret.
- Turn off autocapitalization and autocorrection only on this field. Do not set them for the whole form.
- Dismiss the keyboard on scroll with `.scrollDismissesKeyboard(.interactively)` when the form sits in a `ScrollView` or `Form` (iOS 16+). **Verified** that the modifier and `ScrollDismissesKeyboardMode` exist; the `.interactively` case name is **Unverified**.
- Do not set `emailIsFocused = true` on appear when the screen has other content the person has not read yet. Focus the field only when the screen exists to ask for the address. The sample focuses on macOS because the form is its own sheet or card.
- Dismissing the sheet or window while a request is in flight must not lose the result. Hold the request in the model that owns the form, not in the view.

## Return and Escape

- `.keyboardShortcut(.defaultAction)` is Return with no modifiers and marks the default button on macOS; `.keyboardShortcut(.cancelAction)` is Escape (**Verified**).
- `.onSubmit` also runs when the person presses Return in the field (**Verified**). Whether Return in the field triggers `onSubmit`, the default button, or both is **Unverified**, so `send()` ignores a second call while a request is in flight.

## Accessibility APIs

Rules are in `signup-form-rules.md`.

- **Labels.** The `TextField` title is the accessible name. Use `accessibilityLabel(_:)` only when the visible text does not describe the control, for example an icon button (**Verified**; the `LocalizedStringResource` overload is iOS 16+ and macOS 13+).
- **Voice Control and Full Keyboard Access.** If the spoken name differs from the visible text, add `accessibilityInputLabels(_:)` with alternatives in order of importance (**Verified**, iOS 14+, macOS 11+).
- **Dynamic Type (iOS).** Use system text styles (`.headline`, `.footnote`) and no fixed heights. HIG says to support text enlarged by at least 200 percent (**Verified**). Check the form at the largest accessibility size. If the two buttons do not fit side by side, stack them: `ViewThatFits` (iOS 16+, macOS 13+, **Verified**) can choose between an `HStack` and a `VStack`. For previews, `dynamicTypeSize(_:)` sets a size (**Verified**).
- **Errors.** Announce them: `AccessibilityNotification.Announcement("...").post()` (iOS 17+, macOS 14+, **Verified**; it lives in the Accessibility framework). Moving VoiceOver focus to the error with `@AccessibilityFocusState` and `.accessibilityFocused(_:)` is also possible (**Verified** that both exist, iOS 15+, macOS 12+).

## Hosting in another framework

To use this form in a UIKit app, host it in a `UIHostingController` (**Verified**, iOS 13+); in an AppKit app, in an `NSHostingController` (**Verified**, macOS 10.15+). This is usually less work than rebuilding it. See `signup-form-uikit.md` and `signup-form-appkit.md` for the native equivalents.

## Not verified in this file

- The `LocalizedStringKey` overload of `TextField(_:text:prompt:)` on iOS 15.
- The `.interactively` case of `ScrollDismissesKeyboardMode`.
- That QuickType suggests the person's addresses for `.emailAddress` on iOS.
- Whether the Mac text system autocorrects an email field, and what `.autocorrectionDisabled()` changes there.
- Whether `.submitLabel(_:)` has any visible effect on macOS.
- Whether Return in a focused SwiftUI `TextField` on macOS triggers `onSubmit`, the default button, or both.
- That the `#if`-branched sample compiles on every deployment target; check it on yours.
