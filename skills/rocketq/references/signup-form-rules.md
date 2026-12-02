# Email sign-up form: rules for every platform

What a good email sign-up form does, on iOS, iPadOS and macOS. This file is vendor-neutral and framework-neutral. It holds the rules and their Apple verification; the code is in the framework files.

Start with `signup-form-optimize.md`. It tells you when to read this file and which sections matter for the form in front of you.

Verification marks used below:

- **Verified**: checked against Apple's developer documentation or Human Interface Guidelines while writing this file.
- **Unverified**: not checked against an Apple source. Treat as general practice and confirm before relying on it.

## Where and when to ask

- Ask after the first moment of value (the first finished task, the first export, the first successful result), not on first launch. People who have not seen the app work have no reason to hand over an address.
- Make it skippable with a button of the same visual weight as the submit button. "Not now" is better than a small hidden close icon.
- Never gate the app, a feature, or a purchase on the address. App Review Guideline 5.1.1(v) says apps may not require users to enter personal information to function unless it is directly relevant to the core functionality (**Verified**). A marketing or lifecycle email list is not core functionality.
- Do not ask on the paywall or inside the purchase flow. A form there competes with the purchase.
- If the person skips, remember it and do not ask on every launch. Asking again once, at a later value moment, is reasonable. Keep a way to sign up later (settings or an "About" screen).
- When building a new form, ask for the address only. No name, no password, no extra fields: every field lowers completion. When improving an existing form, leave optional fields it already has (such as a first name) in place and do not recommend removing them. You may mention, as a possible conversion gain the owner can weigh against what the field is used for, that dropping it could raise completion. Never add fields.
- A text field is the right control here, because an address cannot be picked from a list. HIG says to present a text field only when necessary (**Verified**), so do not add more of them.

## Validation: lenient, never a gate

- Trim whitespace before sending. Pasted and autofilled addresses often have a trailing space.
- Check only for the shape `text@text.text` with no spaces. Do not write a strict RFC 5322 regular expression. Valid addresses exist that strict patterns reject, and a rejected real address is a lost customer.
- Do not check whether the domain exists or whether the mailbox exists. The confirmation email is the real validation: if the link is never tapped, the address is not used.
- Validate when the person submits. For a single field this is the right moment; HIG says an email address is best validated when people move to another field, which for one field means when they press return or the button (**Verified**).
- Show the error next to the field in text, not by colour alone. HIG says to convey information with more than colour alone (**Verified**). Say what to do: "That does not look like an email address. Check it and try again."
- Keep the typed text after any error. Never clear the field.
- A network failure is not a validation failure. Say that the request failed, keep the text, and let the person try again or skip.
- The form must never block the app. The person can always press "Not now", and a failed request must not trap them.

The shape check used by every sample in these references. Lenient on purpose: text, one "@", then a domain with a dot and no spaces. The server and the confirmation email decide whether the address is real.

```swift
extension String {
    var looksLikeEmailAddress: Bool {
        guard !contains(where: \.isWhitespace),
              let at = firstIndex(of: "@"), at != startIndex else { return false }
        let domain = self[index(after: at)...]
        return !domain.contains("@") && domain.contains(".") && !domain.hasPrefix(".") && !domain.hasSuffix(".")
    }
}
```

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

Rules that hold on every platform. The APIs are in the framework files: `signup-form-swiftui.md`, `signup-form-uikit.md`, `signup-form-appkit.md`.

- **Labels.** Every field has a visible label and a title or accessibility label that VoiceOver reads. Add an accessibility label only when the visible text does not describe the control; Apple's guidance is not to repeat the control type ("Play", not "Play button") (**Verified**).
- **Errors.** Show the error as text next to the field and announce it so VoiceOver users hear it. Do not rely on the announcement alone, because it does nothing when VoiceOver is off (**Verified**).
- **Colour.** Do not rely on red alone, and prefer system colours: they adapt to Increase Contrast and Dark Mode (**Verified**, HIG Accessibility). Pair the message with an icon and text.
- **Text size.** Use system text styles and no fixed heights. Dynamic Type exists on iOS, iPadOS, tvOS, visionOS and watchOS, not on macOS (**Verified**, HIG Typography).
- **Touch targets.** Buttons should be at least 44 by 44 points on touch platforms. **Unverified** in this pass; confirm in the HIG.
- Test with VoiceOver: the field, the consent line, the privacy link, both buttons and the error must each be reachable and read in a sensible order. On the Mac also test with Full Keyboard Access.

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

## Not verified in this file

- Legal requirements for consent and unsubscribe in any region.
- That an unsubscribe link satisfies the "easy way to withdraw consent" wording of Guideline 5.1.1(i).
- The 44-point minimum touch target.
- Whether the App Privacy label rules differ for apps distributed outside the Mac App Store.
