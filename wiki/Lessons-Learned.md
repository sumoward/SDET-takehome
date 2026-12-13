---
title: "Lessons Learned — Ethyca SDET Take-Home (DSR E2E Test Suite)"
company: ethyca
repo: sumoward/SDET-takehome
upstream: ethyca/SDET-takehome
role: "Software Development Engineer in Test (SDET)"
languages:
  - Python
  - YAML
stack:
  - Playwright
  - Pytest
  - Ruff
challenge_type: sdet-e2e-automation
updated: 2026-12-13
tags:
  - coding-test
  - lessons-learned
  - ai
  - ethyca
---

# Lessons Learned — DSR E2E Test Suite (`SDET-takehome`)

## What We Learned About AI

- **AI-generated E2E suites can silently over-promise coverage if assertions are softened.** Exploratory tests that log a missing UI control instead of failing can produce a green pytest run without actually proving an acceptance criterion. Auditing the suite honestly — and stating explicitly in `README.md` that a passing run does not prove consumer download delivery or package contents — is essential when reviewing AI-authored tests.
- **Separating offline unit checks from live browser tests makes AI-assisted maintenance practical.** When remote staging tenants (`*.fides-staging.ethyca.com`) expire or stop resolving, gating live Playwright tests behind `--run-live` while running config and synthetic-data checks (`tests/offline`) by default lets CI and future sessions verify changes deterministically without browser installs or credentials.
- **Credential hygiene requires explicit guardrails.** AI-generated test harnesses often default to inline test passwords or checked-in `.env` values. Standardizing on `.env.example` + environment variables (`FIDES_USERNAME`, `FIDES_PASSWORD`) and keeping artifacts (screenshots, videos, traces) opt-in prevents accidental secret or PII leaks.

## What We Learned About the Languages & Stack

- **Pytest + Playwright + YAML environment profiles (`config/environments.yml`) is a clean, extensible SDET architecture.** Supporting `--env=local|dev|prod` (while refusing to run destructive tests against `prod`) and exposing Playwright flags (`--browser`, `--headed`, `--slowmo`) makes the suite genuinely multi-environment rather than hardcoded to a single URL.
- **Browser isolation is not data isolation.** Closing a Playwright browser context cleans up cookies and local storage, *not* server-side identities or DSR records created in Fides or Cookie House. Real E2E suites need synthetic email domains, API-level teardown hooks, or disposable test tenants.
- **Static linting (`ruff`) catches drift across large test directories.** Keeping `pyproject.toml`, `pytest.ini`, and `.pre-commit-config.yaml` aligned prevents dead imports and inconsistent fixtures from accumulating across `tests/offline`, `tests/testsunit`, `tests/testsintegration`, and `tests/testse2e`.

## The Nature of These Coding Tests

- **Ethyca's SDET challenge evaluates test strategy and critical thinking more than raw selector count.** Testing DSRs end-to-end spans three separate applications (Cookie House, Privacy Center, Fides Dashboard) plus asynchronous side effects (email verification, downloadable access packages, erasure propagation). Recognizing what *can* and *cannot* be verified from the browser alone — and proposing an isolated mailbox and tenant-reset strategy — is what senior SDETs are judged on.
- **Cloud-hosted take-homes decay once the 7-day interview credentials expire.** Just like `fde-takehome`, the staging URLs eventually go offline. Designing an offline verification tier (`tests/offline`) alongside clearly documented live-run instructions keeps the repo healthy in CI indefinitely.
- **Across all 5 Ethyca challenges, one theme dominates: realistic ambiguity.** Every Ethyca take-home deliberately omits details (edge cases, expired sandboxes, layered payload bugs, unclear acceptance boundaries) to see how clearly the candidate documents assumptions, gaps, and next steps.

## Key Takeaways for Future Challenges

1. Gate live external-environment tests behind an explicit CLI flag (`--run-live`) so default `pytest` and CI always work offline.
2. Never treat "logged a warning instead of asserting" as verified acceptance coverage — document every untested gap explicitly.
3. Keep secrets out of git via `.env.example` and keep Playwright traces/screenshots opt-in so sensitive data is never leaked into CI artifacts.
