# Email sign-up form in AppKit

The email field and its accessibility APIs for an AppKit app on macOS. This file is vendor-neutral. The rules behind the code are in `signup-form-rules.md`; what is specific to the Mac (sheets, Return and Escape, the sandbox) is in `signup-form-macos.md`. If the app uses SwiftUI for this screen, read `signup-form-swiftui.md` instead.

Verification marks used below:

- **Verified**: checked against Apple's developer documentation or Human Interface Guidelines while writing this file.
- **Unverified**: not checked against an Apple source. Treat as general practice and confirm before relying on it.

## The text field

For an `NSTextField` (**Verified** unless noted). `NSTextField` conforms to `NSTextContent`, which provides `contentType`:

```swift
import AppKit

final class EmailSignupViewController: NSViewController, NSTextFieldDelegate {
    private let emailField = NSTextField()
    private let errorLabel = NSTextField(labelWithString: "")
    private let continueButton = NSButton(title: "Continue", target: nil, action: nil)

    override func loadView() {
        emailField.placeholderString = "name@example.com"      // NSTextField.placeholderString, macOS 10.10+
        emailField.contentType = .emailAddress                 // NSTextContent.contentType macOS 11+, .emailAddress macOS 14+
        emailField.setAccessibilityLabel("Email address")      // short description for VoiceOver
        emailField.target = self
        emailField.action = #selector(submit)                  // sent when the person presses Return
        emailField.delegate = self

        continueButton.target = self
        continueButton.action = #selector(submit)
        continueButton.keyEquivalent = "\r"                    // makes it the default button; Unverified that "\r" is the idiom

        errorLabel.textColor = .systemRed
        errorLabel.isHidden = true

        // Lay out a visible label, emailField, the consent line, a privacy link,
        // errorLabel and the buttons in an NSStackView, then assign it to `view`.
        view = NSView()
    }

    @objc private func submit() {
        let address = emailField.stringValue.trimmingCharacters(in: .whitespacesAndNewlines)
        guard address.looksLikeEmailAddress else {
            errorLabel.stringValue = "That does not look like an email address. Check it and try again."
            errorLabel.isHidden = false
            return
        }
        errorLabel.isHidden = true
        // Send `address` and the consent text, then show the "Check your inbox" state.
    }
}
```

- The action of a text field is sent when the person presses Return (**Verified**, `NSTextField` documentation). Set it with `target` and `action`.
- Move focus with `window?.makeFirstResponder(emailField)` (**Verified**). Do it once the view is in a window, for example in `viewDidAppear()`.
- To react to the person leaving the field, implement `controlTextDidEndEditing(_:)` from `NSControlTextEditingDelegate` (**Verified**). For one field, validate on submit instead.
- `control(_:textView:doCommandBy:)` lets the delegate handle key bindings such as the Escape key (**Verified**). Use it only if Escape must do something other than the system default.
- `NSButton` has no default key equivalent. You set `keyEquivalent` yourself (**Verified**). Which value marks the default button on every OS version is **Unverified**, so test that Return triggers the button.
- A static label is `NSTextField(labelWithString:)` (**Verified**, macOS 10.12+).
- To reuse the SwiftUI form from `signup-form-swiftui.md` in an AppKit app, host it in an `NSHostingController`. This is usually less work than rebuilding it. `NSHostingController` is an AppKit view controller that hosts a SwiftUI view hierarchy (**Verified**, macOS 10.15+).

## Accessibility APIs

Rules are in `signup-form-rules.md`.

- **Labels.** Use `setAccessibilityLabel(_:)` on the field when the visible text does not describe it (**Verified**, macOS 10.10+).
- **Errors.** Announce them with `NSAccessibility.post(element:notification:userInfo:)`, notification `.announcementRequested`, and the `.announcement` key in the user info (macOS 10.7+, **Verified**). Without VoiceOver the notification does nothing (**Verified**), so keep the visible error text.

## Not verified in this file

- Which `keyEquivalent` value marks the default `NSButton` on all macOS versions.
