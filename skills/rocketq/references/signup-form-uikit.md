# Email sign-up form in UIKit

The email field and its accessibility APIs for a UIKit app on iOS and iPadOS. This file is vendor-neutral. The rules behind the code are in `signup-form-rules.md`. If the app uses SwiftUI for this screen, read `signup-form-swiftui.md` instead.

Verification marks used below:

- **Verified**: checked against Apple's developer documentation or Human Interface Guidelines while writing this file.
- **Unverified**: not checked against an Apple source. Treat as general practice and confirm before relying on it.

## The text field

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
- To reuse the SwiftUI form from `signup-form-swiftui.md` in a UIKit app, host it in a `UIHostingController` (**Verified**, iOS 13+). This is usually less work than rebuilding it.

## Accessibility APIs

Rules are in `signup-form-rules.md`.

- **Labels.** Set `accessibilityLabel` on the field when no visible label is associated with it. Keep a visible label anyway.
- **Dynamic Type.** Use `UIFont.preferredFont(forTextStyle:)` and `adjustsFontForContentSizeCategory = true`. Check the form at the largest accessibility size, and stack the buttons if they do not fit side by side.
- **Errors.** Announce them: `UIAccessibility.post(notification: .announcement, argument: message)` (**Verified**). Keep the visible error text as well.

## Not verified in this file

- `UITextField.spellCheckingType` behaviour for email fields.
- The 44-point minimum touch target (see `signup-form-rules.md`).
