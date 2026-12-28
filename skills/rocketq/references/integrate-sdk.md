# Integrate the RocketQ Swift SDK

Steps to add the RocketQ Swift package to an iOS app so customers' email addresses reach RocketQ. Follow them in order and change nothing else.

## Inputs you must be given

The prompt that installed or invoked this skill supplies these. Do not invent, guess or hard-code them, and do not copy them from an example:

| Input | Looks like | Where it comes from |
| --- | --- | --- |
| App name | the app's display name | the prompt |
| Public key | starts with `rq_pub_` | the prompt (shown in the RocketQ dashboard when the app is connected) |
| Package URL | a GitHub URL | the prompt |
| Package version | a semantic version | the prompt, or the latest release of the package when the prompt names none |

If the app name, public key or package URL is missing, ask for it. If the prompt names no version, use the latest release listed on the package URL. If the person gives you a key that does not start with `rq_pub_`, stop and ask: only the public key belongs in an app.

The public key is designed to ship inside the app, so it is not a secret, but still keep it out of logs, commit messages and screenshots you share. Never ask for or paste an API token for the RocketQ MCP into app code. The MCP token (`ROCKETQ_MCP_TOKEN`) is a different credential and must never be in the app.

## Preconditions

- The app already uses RevenueCat and calls `Purchases.configure(...)` once at startup. The SDK reads the RevenueCat app user ID and sets the email through RevenueCat, so RevenueCat must be configured before RocketQ.
- The RocketQ SDK does not link RevenueCat itself. It works with both the `purchases-ios` and `purchases-ios-spm` packages. **Do not add a RevenueCat package.**
- If the app does not use RevenueCat, stop and report. Do not add RevenueCat for the person.

## Steps

1. **Install the package.** Add the package URL with the supplied version, using "up to next major", and add the `RocketQ` library to the app target. See "Swift Package Manager versus an Xcode project" below.
2. **Configure once, right after `Purchases.configure(...)`**, in the same place: the `init` of the SwiftUI `App` struct, or `application(_:didFinishLaunchingWithOptions:)` in the app delegate.
3. **Call `collect` after the customer submits their address**, where the app already asks for an email.
4. **Stop if there is no email form** (see the stop rule).
5. **Build in Debug** and confirm it compiles. Change nothing else.

Finding the form and deciding what to change in it is covered by `signup-form-optimize.md`; step 3 is its step 5.

### Configure

```swift
import RevenueCat
import RocketQ

// Right after Purchases.configure(...)
RocketQ.configure(
    apiKey: "<PUBLIC_KEY_FROM_THE_PROMPT>",
    revenueCat: RevenueCatLink(
        appUserID: { Purchases.isConfigured ? Purchases.shared.appUserID : nil },
        setEmail: { Purchases.shared.attribution.setEmail($0) }
    )
)
```

- Replace `<PUBLIC_KEY_FROM_THE_PROMPT>` with the key you were given. Do not leave the placeholder in the code.
- Call it once. Do not call it from a view's `body`, from `onAppear`, or on every screen.
- If `Purchases.configure(...)` is in an `App` initializer, place `RocketQ.configure(...)` on the next line in that initializer. In a UIKit app, place it in `application(_:didFinishLaunchingWithOptions:)` after the `Purchases.configure(...)` line.

### Collect

```swift
// After the customer opts in. Stores the address in RevenueCat and sends it to RocketQ,
// which emails a confirmation link first.
RocketQ.shared.collect(
    email: email,
    consentText: "<the consent line shown next to the field>",
    source: "<where this form is, for example onboarding>"
)
```

- Find where the app asks for an email address with the search in `signup-form-optimize.md` (a sign-up, onboarding, newsletter or waitlist form). Call `collect` from that form's existing submit; do not add a second path.
- Call `collect` only after the customer has submitted the form and the address is non-empty.
- Pass `consentText` as the exact line shown next to the field. If the form shows no consent line, add one (see "Consent line" in `signup-form-rules.md`) and pass the same string.
- If the app already calls `Purchases.shared.attribution.setEmail`, **replace** that call. `collect(email:)` does it too. Two calls are redundant.
- Keep the call non-blocking. The customer must be able to continue if it fails.
- Always pass `source`, so the person can see which screens collect addresses. See "Source" below.

### Source

`source` says where in the app the address was asked. RocketQ counts addresses per source.

- Name the screen or moment of the form: `onboarding`, `settings`, `paywall`. Read it from the code around the form, and report the names you chose.
- One fixed name per place. When the app asks in two places, each call gets its own name. When one form view is shown in two places, pass the name in from each place.
- At most 40 letters, numbers, `_`, `-`, `.` or `:`, starting with a letter or number, without spaces. The package leaves anything else out.
- Write it as a literal in the code. Never build it from what the customer typed or from anything about them.
- Keep a name once it has shipped. Renaming it splits the counts.
- If the build says `collect` has no `source` parameter, the resolved package is too old. Update it within the same major version. If the prompt's version rules that out, leave `source` out and say so.

The package sends the app's version on its own. Do not pass it.

## The stop rule

If the app has no email form, **do not invent one**. Stop and report:

- that steps 1 and 2 (package and `configure`) are done, if you did them;
- that no place in the app collects an email address;
- where you looked (files and symbols searched);
- that the person can ask for a form, and that `signup-form-create.md` describes how one is built.

Do not add a form, a screen, or a field on your own, even if it seems small. A form changes the app's design, its App Store privacy answers and its review risk. The person decides.

Related rules:

- Never make the address required to use the app. Keep a skip option.
- Keep a clear line next to the field saying the address is for emails about their account and trial (or whatever the real purpose is).

## Swift Package Manager versus an Xcode project

**An app built from `Package.swift`** (a Swift package that is the app, or a local feature package):

```swift
// Package.swift
dependencies: [
    .package(url: "<PACKAGE_URL_FROM_THE_PROMPT>", from: "<VERSION_FROM_THE_PROMPT>"),
],
targets: [
    .target(
        name: "MyFeature",
        dependencies: [.product(name: "RocketQ", package: "<package identity>")]
    ),
]
```

The package identity is normally the last path component of the URL without `.git`. The product name is `RocketQ`. `from:` means "up to the next major version".

**An Xcode project** (`.xcodeproj`, the common case for apps):

1. File, Add Package Dependencies.
2. Paste the package URL.
3. Set the dependency rule to "Up to Next Major Version" with the supplied version.
4. Add the `RocketQ` library to the **app target** (not only to a test target).

If you cannot drive Xcode's UI, prefer a tool that edits the project safely over hand-editing `project.pbxproj`. If you must edit it by hand, keep the change minimal and rebuild immediately to confirm the project still opens.

If the app already uses a local Swift package for features, add the dependency to the target that contains `App.init` or the app delegate, since that is where `configure` runs. The target that contains the email form needs the dependency too, if `collect` is called there.

Resolve and build from the command line when that helps:

```bash
xcodebuild -resolvePackageDependencies -scheme <Scheme>
xcodebuild -scheme <Scheme> -configuration Debug -destination 'generic/platform=iOS Simulator' build
```

## Validate in a Debug build

1. Build the app in Debug and fix any compile error in code you added. Do not change unrelated code to make the build pass; report it instead.
2. Run the app in a Debug build (simulator or device), open the email form and submit a real address you control.
3. RocketQ emails a confirmation link to that address (double opt-in). The address is used only after the link is opened.
4. In the RocketQ dashboard, the app's Email collecting step has a "Validate my implementation" action. It waits for a Debug build's address to be confirmed and then reports success, or says what likely went wrong. Ask the person to run it, or to tell you what it shows. With the RocketQ MCP connected, `get_setup_status` also shows the source of the last sign-up, so you can check that yours arrived.
5. Remind the person to update the App Store privacy label. The package collects the email address, a user ID, a device ID and product interaction (signals and the `source`), linked to the customer and not used for tracking. Its privacy manifest lists them.

You can claim "it compiles". You cannot claim "it works" until the confirmation link has been opened. Say which of the two you verified.

Never submit a made-up or someone else's address to test.

## Common failures

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `No such module 'RocketQ'` | The library was added to the wrong target, or the package did not resolve | Add `RocketQ` to the app target; re-resolve packages |
| `No such module 'RevenueCat'` in the file with `configure` | The file does not import RevenueCat, or RevenueCat is not linked to this target | Add the import; link the app's existing RevenueCat package to the target. Do not add a second RevenueCat package |
| Duplicate RevenueCat symbols or two copies of RevenueCat | A RevenueCat package was added next to the existing one | Remove the extra package |
| Package version cannot be resolved | A version that does not exist, or a typo in the URL | Use exactly the URL and version from the prompt |
| Nothing arrives in RocketQ | `configure` runs before `Purchases.configure`, or never runs | Move it directly after `Purchases.configure(...)`; call once |
| The request is rejected | The key is wrong, from another app, or not the public key; or the app's bundle ID differs from the one connected in RocketQ | Re-check the key from the dashboard and the bundle ID |
| `collect` is called but no confirmation email arrives | Typo in the address, spam folder, or the sending domain is still being verified (the dashboard shows "Awaiting DNS processing") | Check the address and the dashboard's sending status |
| The same address is submitted repeatedly and stops working | Requests are limited per install and per address | Do not loop or retry in a tight cycle; wait |
| Two email updates reach RevenueCat | The old `setEmail` call was kept next to `collect` | Remove the old call |
| `Purchases.shared` crash in `appUserID` | `Purchases.isConfigured` was not checked | Keep the `Purchases.isConfigured ? ... : nil` guard from the snippet |
## What not to do

- Do not change the version in the prompt, even to a newer one.
- Do not store the key in a file that is not part of the build, or commit a secret token.
- Do not add analytics, extra RocketQ calls, or other SDK features that were not asked for.
- Do not refactor the app's networking, state or navigation while integrating.
- Do not send test addresses that are not yours.
