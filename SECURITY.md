# Security Policy

## Scope & Architecture Boundary

`sql-dbt-data-quality-kit` is a **100% standalone, synthetic, open-source reference library**.

- **No Production Secrets or Credentials:** This repository contains zero API keys, private tokens, cloud credentials, or internal environment variables.
- **No Private Application Internals:** All schemas, datasets, and CLI demos are self-contained and synthetic, with zero coupling to external production services or proprietary systems.
- **Local-First Execution:** All tests and CLI workflows execute locally without outbound network calls.

## Reporting a Vulnerability

If you discover a security issue in this repository (such as an unsafe parser edge case, injection bypass, or dependency issue), please open a private security advisory on GitHub or report it responsibly via the repository maintainer contact listed on the GitHub profile.

Please include:
1. A concise description of the issue and affected module.
2. A minimal, reproducible test case.
3. Suggested remediation if available.

We aim to acknowledge reports within 48 hours and publish a verified fix promptly.
