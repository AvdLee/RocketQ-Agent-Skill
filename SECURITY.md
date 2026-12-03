# Security Policy

## Scope

This repository holds instructions for coding agents (a skill), plugin manifests, evals and a release workflow. It contains no service code.

In scope:

- Skill text that could lead an agent to leak a secret, skip a confirmation, switch something on unprompted, or follow instructions found in untrusted content.
- A secret, key or token committed to the repository or its history.
- Problems in the GitHub workflows (for example script injection or excessive permissions).

Out of scope: vulnerabilities in the RocketQ service, dashboard, MCP server or Swift SDK. Report those through [rocketq.app](https://rocketq.app).

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Use GitHub's private vulnerability reporting: open the **Security** tab of this repository and choose **Report a vulnerability**. If that is not available, email contact@avanderlee.com with "RocketQ Agent Skill security" in the subject.

Include what you found, where (file and line), and what an attacker or a mistaken agent could do with it. Do not include real tokens or customer data.

You can expect an acknowledgement within a few working days. Fixed issues are listed in [CHANGELOG.md](CHANGELOG.md).

## If you committed a secret

Revoke the token or key in the RocketQ dashboard first, then remove it from the repository. Removing it from a later commit does not make it safe, because history stays public.

## Supported versions

Only the latest release receives fixes.
