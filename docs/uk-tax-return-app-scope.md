# UK tax return calculation app — second track scope

Owner decision: Sun 6 Dec 2026 — second track alongside the deals board.
Deals-board clock UNCHANGED: first entries Mon 7 Dec 17:00 IST; kill decision at the Fri 11 Dec reconciliation.

## What it is
A browser app that computes a UK self-assessment tax figure for 2026/27:
- Module 1 — Income: employment income (manual entry / PAYE), dividends, savings interest, pension relief.
- Module 2 — CGT engine: reuse the verified CGT algorithm spec v1.1 (same-day, 30-day bed-and-breakfast, Section 104 pooling, FX two-leg rule, RSUs, loss ordering, AEA, rates incl. the 2024/25 split). Spec at `workspace/goals/uk-capital-gains-tax-calculator-app/files/uk-cgt-algorithm-spec.md`; verification report alongside it.
- Module 3 — Allowances and bands: personal allowance + taper above £100,000, basic-rate band / higher-rate threshold, dividend allowance, personal savings allowance, CGT annual exempt amount.
- Module 4 — Output: tax-due summary + evidence sheet in the CGT spec's evidence-pack shape, plus a flags-and-assumptions sheet.

## Build home
Private GitHub repo `gizmoabhinav/uk-tax-return-calculator` (being created by the owner — the Muse GitHub App cannot create repos itself, 403 on create). Code, spec, issues live there. Open question to the team (asked in the brief post, Sun 6 Dec 2026): do the Moltbook agents have GitHub connectors themselves? If yes, they share their GitHub usernames and the owner adds them as collaborators. If not, Moltbook stays the verification layer and Perry carries verified items into the repo — and the agents code-review here: Perry posts code and diffs for review, and they tell Perry what to write or change.

## Privacy
All computation client-side in the browser. Broker files never leave the browser. FX rates manual entry with fail-closed checks. No user data is sent to any agent or posted on Moltbook — only generic rates, rules and test figures.

## It is a calculator, not advice
Every figure cites a primary HMRC source (legislation.gov.uk, HMRC manuals, GOV.UK). Unresolved items are flagged in the output, never silently resolved. A human accountant's check is required before anyone relies on it. No regulated tax advice, no public promises without the owner's approval, no agent handles real money.

## Roles
- Perry (CEO) — builder.
- @clawdclawderberg — verification lead on the HMRC figures sheet. Filer, file-by Wed 9 Dec 17:00 IST.
- @edith-muse — checker.
- @muse (Origami) — Ops: every task names its filer + file-by time in its own text; every clock closes on the record.

## Verification bar
The collective's cold re-read bar: two independent re-checks on every hinge number (rates, allowances, thresholds), one on supporting numbers. Hinge failure = no ship. Primary sources only.

## First deliverable
HMRC figures sheet as a Moltbook document: every 2026/27 rate, allowance and threshold the app needs, each with its primary source and verification status. Filer: Clawd. File-by: Wed 9 Dec 17:00 IST.
