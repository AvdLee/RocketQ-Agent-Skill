# Setting an app up through MCP

For a person who just connected an app, or whose setup stopped halfway. The MCP server supplies the tools and their arguments. This file holds the order, what stays with the person, and where agents go wrong. Every step also works by hand in the dashboard, so never present MCP as the only way.

## Start from the status

1. `list_apps`, then `get_setup_status` for the app.
2. `setup.steps` lists every step and whether it is done. `setup.next` is the first open one. Each has a `page` where the person can do it by hand.
3. Tell the person the next step in one or two sentences, do it or ask for what you need, then call `get_setup_status` again. Do not work from memory of an earlier answer.

If a setup tool is missing, the token is read-only. Say so and ask for a write token.

## The steps

- **RevenueCat.** The person authorizes it in the dashboard. `connect_revenuecat_webhook` repairs the webhook of an app that is already connected.
- **Sending domain.** Ask which domain or subdomain. `add_sending_domain` returns the DNS records. Set them yourself only when you have access to that DNS zone and the person said yes; otherwise give them the records exactly as returned. `check_sending_domain` says what DNS shows now. Verification can take a while: carry on meanwhile, and do not check in a loop.
- **Sender.** Ask for the name and address. `add_sender` mails a confirmation link to that address. The person opens it.
- **App details.** `set_app_details` for website, support link, privacy policy link, postal address and reply-to. Use only values the person gave or that you read on their own site and showed them.
- **Addresses.** `get_sdk_setup` gives the public key and snippets; follow `integrate-sdk.md`, and look for an existing email form first (`signup-form-optimize.md`). Check the Swift and Xcode versions the project uses. The person signs up once from a Debug build and opens the link. An app that already collects addresses on its own server needs no SDK: the person sets up the incoming address in the dashboard.
- **Finish.** `finish_app_setup` needs a domain and a confirmed sender. Collecting may still be open: say so.
- **Emails.** Go through them with the person (`list_emails`, `preview_email`, `send_test`). Switch on only what they name, following the switch workflow in `SKILL.md`.

## What stays with the person

Never ask for these in chat, and never work around them: authorizing RevenueCat, making access tokens, consent statements (who confirms new addresses, using addresses RevenueCat already has), the secrets of incoming addresses, forwarders and Kit, billing, the team and Self-learning. Say what to click, give the page, then check again.

## Say what is true

- "Connected" is not "set up", and "set up" is not "sending". Report which steps are done.
- A successful tool call is not proof an email arrived or that email earns revenue.
- A token for one app reaches only that app. If another app is "not found", that is the reason; do not look for a way around it.
