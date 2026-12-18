# Request Cost Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Show input, output and total cost under the Generate page's questions.
**Architecture:** Pure pricing logic in `pricing_be.py`; the page fetches (cached) and displays.
**Tech Stack:** urllib (stdlib) for the price list, Pydantic `Decimal`, Streamlit cache.
**Spec:** `docs/superpowers/specs/2026-12-09-request-cost-design.md`

## Global Constraints
- Generate page only. Never commit. Run `uv run ruff check --fix` after edits.

## Review Focus
1. Price list unreachable → questions still shown, "Price unavailable".
2. Model missing from the price list → "Price unavailable", not a crash.
3. Exact money math: 375/194 tokens → $0.0001345 exactly (Decimal, no float rounding).
4. Cost stays on screen after other clicks (session state).
5. Compare and Tune pages unchanged.

### Task 1: Pricing logic — `models_be.py`, `pricing_be.py`, `tests/test_pricing.py`
- [ ] Tests (find / missing model / exact cost) → FAIL → implement → PASS
### Task 2: Tokens and model in `LLMResponse` — `questions_be.py`, `tests/test_settings.py`
- [ ] Extend result test → FAIL → implement → PASS
### Task 3: Generate page — `app_pages/generate_questions_fe.py`, `tests/test_pages.py`
- [ ] Page tests (cost shown and kept; price unavailable) → FAIL → implement → PASS
- [ ] Ruff, hook, real run in headless browser
