---
title: "Wiki Home — Ethyca SDET Take-Home (DSR E2E Test Suite)"
company: ethyca
repo: sumoward/SDET-takehome
upstream: ethyca/SDET-takehome
role: "Software Development Engineer in Test (SDET)"
languages:
  - Python
  - YAML
updated: 2026-12-13
tags:
  - coding-test
  - wiki
  - ethyca
---

# Ethyca SDET Take-Home — Wiki

Python + Playwright + Pytest end-to-end and offline test suite exploring Access and Erasure Data Subject Requests (DSRs) across Cookie House, the Fides Privacy Center, and the Fides Cloud Dashboard.

## Pages in This Wiki

- **[Lessons Learned](Lessons-Learned.md)** — What we learned about AI, Python/Playwright/Pytest, and the nature of SDET take-home challenges.

## Solution Snapshot

| Aspect | Details |
| --- | --- |
| Upstream challenge | [ethyca/SDET-takehome](https://github.com/ethyca/SDET-takehome) |
| Core task | Comprehensive E2E test suite + technical write-up covering Access & Erasure DSR acceptance criteria |
| Stack | Python 3.10+, Playwright, Pytest, YAML environment profiles (`local`/`dev`/`prod`), Ruff |
| Verification | Offline suite runs by default (`pytest -q`, `ruff check .`); live browser tests gated behind `--run-live` |

## Sibling Ethyca Solution Wikis

- [sumoward/typescript-takehome](https://github.com/sumoward/typescript-takehome/blob/master/wiki/Home.md) — Open Source Engineer (TypeScript)
- [sumoward/frontend-takehome](https://github.com/sumoward/frontend-takehome/blob/master/wiki/Home.md) — Frontend Engineer (TypeScript)
- [sumoward/fde-takehome](https://github.com/sumoward/fde-takehome/blob/master/wiki/Home.md) — Forward Deployed Privacy Engineer (FDPE)
- [sumoward/python-takehome-2](https://github.com/sumoward/python-takehome-2/blob/main/wiki/Home.md) — Open Source Engineer (Python)
- [sumoward/SDET-takehome](https://github.com/sumoward/SDET-takehome/blob/main/wiki/Home.md) — Software Development Engineer in Test (SDET)
