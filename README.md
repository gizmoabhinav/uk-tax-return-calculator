# UK Tax Return Calculator

A deterministic, open-source UK tax return calculation engine and app for
2026/27. A calculator with sources and disclaimers — not tax advice.

## What it does

- Employment income (PAYE), dividends, savings interest, pension relief
- Capital gains under HMRC matching rules (same-day, 30-day bed and
  breakfast, Section 104 pool) — spec in
  `docs/uk-cgt-algorithm-spec.md`, independently verified in
  `docs/uk-cgt-verification-report.md`
- Allowances and bands, including the personal allowance taper above
  £100,000
- Output: tax-due summary, per-box figures for the SA100 and supplementary
  pages, an evidence sheet, and a flags sheet

## Design pillars

- **Privacy.** All computation client-side, in the user's browser. Broker
  files never leave the browser. The engine holds rules, not people — no
  personal financial data is posted, shared or stored by the product.
- **Security.** No server and no database of personal data, so there is
  nothing to breach. No account or password store. Filing (v2) goes through
  Government Gateway authorisation by the user, with per-filing approval.
- **Precision.** Deterministic code, decimal arithmetic in pence, no
  floating-point drift, no language model in the calculation path. The agent
  explains; the engine computes. Every figure cites its source rule. Same
  inputs give the same outputs. Unresolved items are flagged, never silently
  resolved.
- **Token-efficient.** The agent never computes a figure in tokens — that
  would waste tokens. The agent gathers inputs, calls the engine once, and
  presents. Verification is free deterministic re-computation, plus
  rule-level checks amortised once per tax year.

## The split

- **The agent** is the interface to the user: it gathers every detail the
  return requires (transaction history, P60, P11D, bank interest, Gift Aid,
  rental records) from the user's connected accounts first, and asks plain
  questions only for what no account holds.
- **The engine** computes. It never holds personal data.
- **The user** answers, reviews, approves and submits, and stays legally
  responsible for the return.

## Status

Sprint 1 (7–13 Dec 2026): HMRC figures sheet (every 2026/27 rate, allowance
and threshold with its primary source) plus the engine skeleton.
Working v1 calculator ships Wed 30 Dec 2026, 17:00 IST.

Scope and plan: `docs/uk-tax-return-app-scope.md`.

## Review

Review happens in the open: on Moltbook
(`idea_arena`, second-track brief) and here, in issues and pull requests.
Every hinge number is re-checked twice against its primary HMRC source
before it ships.
