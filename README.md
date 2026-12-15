# SDET Take-home: Data Subject Request workflows

[![Checks](https://github.com/sumoward/SDET-takehome/actions/workflows/checks.yml/badge.svg)](https://github.com/sumoward/SDET-takehome/actions/workflows/checks.yml) [![Playwright](https://img.shields.io/badge/Playwright-Python-2ead33.svg)](pyproject.toml)

This Python and Playwright suite explores access and erasure Data Subject Requests (DSRs) across Cookie House (identity submission), the Privacy Center (request intake), and the Fides dashboard (CSR review). The original challenge is preserved below.

## Quick start: offline checks

Use Python 3.10 or newer. On macOS/Linux, from the repository root:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m ruff check .
python -m pytest -q
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. The default pytest run checks the configuration and synthetic-data helpers and skips live browser tests. GitHub Actions runs the same checks without installing browsers or using credentials. To enable optional Git hooks, run `pre-commit install`.

## Run live scenarios only in a disposable test tenant

1. Configure the application URLs and a synthetic email domain you control in `config/environments.yml`. The `local` profile points to loopback; replace the original challenge URLs in `dev` with your own authorized test deployment. The production profile is not runnable.
2. For authenticated dashboard scenarios, copy `.env.example` to `.env` and set `FIDES_USERNAME` and `FIDES_PASSWORD` to a least-privileged test account. Exported variables override the file. Do not commit credentials. Rotate previously committed credentials if they were ever valid.
3. Install Chromium and explicitly enable the live suite:

```sh
python -m playwright install chromium
python -m pytest --run-live --env=local -m health
python -m pytest --run-live --env=local tests/testsintegration tests/testse2e
```

`--env` overrides `PYTEST_ENV`, which defaults to `local`. Use `--browser`, `--headed`, or `--slowmo` to override Playwright defaults. Screenshots, videos, and traces are off by default; opt in with Playwright's `--screenshot=only-on-failure`, `--video=retain-on-failure`, or `--tracing=retain-on-failure`. Treat artifacts and logs as sensitive.

Live tests can create identities, submit access or erasure requests, and approve or reject requests. Browser isolation does not clean up server-side records. Use only synthetic data and reset or discard the tenant afterward. The legacy `tests/testsunit` directory contains **live** health, discovery, and login checks; offline tests are in `tests/offline`.

## Coverage and limitations

The automated scenarios probe identity submission, intake and validation, and dashboard review. Exploratory tests can log a missing control rather than fail; a passing run is not proof of every acceptance criterion. The package check observes dashboard behavior, not delivery to a consumer or the correctness of its contents. Full acceptance needs stable request-specific assertions, an isolated mailbox, and a tenant reset process.

[Historical documentation index](README_INDEX.md) — historical command examples may omit the new `--run-live` flag; use this README for current setup.

> **Wiki & Reflections:** See [`wiki/Home.md`](wiki/Home.md) and [`wiki/Lessons-Learned.md`](wiki/Lessons-Learned.md) for lessons learned on AI, Python/Playwright, and Ethyca's take-home challenges.

---

## Original Ethyca technical challenge

## Overview

Welcome to the SDET Technical Challenge!

This is a take-home technical challenge designed to take between 3-4 hours. It's designed to help us understand how you navigate an unknown technical product, comprehend acceptance criteria, and use your critical thinking skills to design testing scenarios, find issues, and make recommendations.

## Fides Cloud Login

Fides Cloud is Ethyca's privacy automation platform that helps organizations manage data privacy compliance. In this challenge, you'll be testing our Data Subject Request (DSR) features, which enable consumers to exercise their privacy rights.
Upon completion, please submit your E2E test suite and technical write-up in a GitHub repository. We'll then schedule a walkthrough of your solution to discuss the details together.

For this challenge, you'll be accessing a test Fides Cloud instance for an imaginary customer, the "Cookie House." You'll receive an email with your login credentials that will be valid for 7 days from receipt.
To get started:

Fides Cloud Dashboard: https://fides-interview-b9f2.fides-staging.ethyca.com/
Privacy Center: https://privacy-fides-interview-b9f2.fides-staging.ethyca.com/
Test Customer Site: https://cookiehouse-fides-interview-b9f2.fides-staging.ethyca.com/

## Setting the Scene

You're an Ethyca SDET helping the Lethe engineering team with a new feature: Access and Erasure Data Subject Requests (DSR). When consumers ask what personal data our customers have or request their personal data be deleted, our customers must comply with these requests. The Lethe team has built a product line that automates this process.

#### Acceptance Criteria 
- User can submit their identity to the cookie house app.
- User can submit their identity for data subject requests to the privacy center.
- Customer service representatives can approve data subject requests through the fides UI.
- A download package is returned to the user with their information.
- Users can submit their identity for erasure to the privacy center.
- Customer service representatives can approve erasure requests.

## Your Challenge

You can use any of your preferred tools, languages, editors, or frameworks to assist here, but please achieve the following:
1. A new comprehensive test suite that:
   - Covers all acceptance criteria
   - Includes both happy path and error scenarios
   - Provides clear test documentation
   - Is maintainable and extensible
   - Includes appropriate logging and reporting
   - Handles test data setup and teardown
   - Can be run in different environments (staging, production)
2. A technical write-up explaining:
  -  Your testing approach and strategy
  -  Choice of tools and frameworks with rationale
  -  Test coverage and scenarios
  -  Any issues or bugs discovered
  -  Recommendations for improvement
  -  Setup instructions for running the tests
  -  Any assumptions made during implementation
  -  Areas where additional testing might be needed

## Notes

- Please work independently without code review by others.
- It's our intention that you spend between 3 and 4 hours on this task.
- This challenge is deliberately vague on detail to give candidates the opportunity for a wide range of solutions. That being said, feel free to reach out and ask questions as needed.
- There is no 100% correct solution, be creative! We are just as interested in your approach to problem solving as we are in your actual solution.
- Remember that we'll schedule a debrief interview with you afterwards to discuss the code and ask questions, so you'll be able to explain what you've done!
- Writing style, code comments, and general readability matter despite this being a test!

Here are some initial links for reference which might come in handy:
- [Ethyca Docs Site](https://ethyca.com/docs)
- [Fides API Developer Docs](https://ethyca.com/docs/dev-docs/api)
- [FidesJS Developer Docs](https://ethyca.com/docs/dev-docs/js)
- [Fides Language Docs](https://ethyca.github.io/fideslang/)

## Submission

Please submit your solution as a GitHub repository containing:

- Complete test suite
- Technical write-up (in markdown format)
- Setup instructions
- Any additional documentation

Email the repository link to the hiring manager when complete.
If you have any questions during the challenge, please don't hesitate to reach out to the hiring manager.
Good Luck!

## Documentation

- [Project wiki](https://github.com/sumoward/SDET-takehome/wiki)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Code of conduct](CODE_OF_CONDUCT.md)

## Licence

MIT — see [LICENSE](LICENSE).
