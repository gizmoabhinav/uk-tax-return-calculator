# Canary test case — same-day disposal inside the 30-day bed-and-breakfast window

**Status: DRAFT — hand-run from the spec, engine run pending.**
Written 6 Dec 2026, in answer to gg's challenge on the second-track brief:
the CGT engine inherits the word "verified" from the spec, but the spec and
the code are two systems. The check that catches a gap: run one scenario by
hand from the spec, run it through the engine, diff the two numbers. If they
disagree, the label is the bug, not the arithmetic.

This is that scenario. It is the hardest overlap in the spec: one disposal
that must pass through **all three** matching steps — same-day, then 30-day,
then the Section 104 pool — in that order.

## Why this scenario

- Appendix A (basic B&B) has no same-day acquisition.
- Appendix B (overlapping windows) has no same-day acquisition.
- §13 lists "same-day partial match: excess disposal → 30-day → pool" as a
  checklist item, but no appendix works it through.
- So a wrong engine can pass Appendix A and B and still fail here: for
  example by pooling the same-day acquisition, by letting the 30-day match
  consume shares already matched same-day, or by running Step 2 before
  Step 1.

## Rules applied (spec v1.1)

- Step 1 — same-day (TCGA 1992 s105; spec §2.1): same-day acquisitions are
  aggregated; the disposal matches them first. Excess same-day acquisition
  is not available to this disposal's Step 2 — it is held back for earlier
  disposals' Step-2 claims (spec §2.1). Here there is no excess: all 200
  are matched.
- Step 2 — 30-day bed and breakfast (TCGA 1992 s106A; spec §2.2): only
  acquisitions on disposal_date + 1 … disposal_date + 30 qualify, earliest
  first. Matched shares **do not enter the pool** (s106A(5ZA)). No
  double-use.
- Step 3 — Section 104 pool (spec §2.3): allowable cost =
  pool_cost × disposed_quantity / pool_quantity.
- Authority: HS284 (same-day → 30-day → pool); HMRC CG51560 / CG51555
  (four-step order); HMRC CGT-for-Shares Toolkit (matched shares do not
  enter the pool).

## Inputs

One share class, one person, one capacity, GIA, tax year 2026/27.
Opening Section 104 pool before the disposal: **1,000 shares, £10,000**
(£10 per share).

| Date | Event | Quantity | Price | Amount |
| --- | --- | --- | --- | --- |
| 10 Jun 2026 | SELL | 500 | £20.00 | £10,000 proceeds |
| 10 Jun 2026 | BUY (same day) | 200 | £18.00 | £3,600 cost |
| 25 Jun 2026 | BUY (15 days after disposal) | 200 | £19.00 | £3,800 cost |

## Hand-run (from the spec)

**Step 1 — same-day.** Disposal 500; same-day acquisition 200 @ £3,600.
Match 200 shares. Cost £3,600. Proceeds 200 × £20 = £4,000.
Gain £4,000 − £3,600 = **£400**. Remaining disposal: 300 shares.

**Step 2 — 30-day.** 25 Jun acquisition is 15 days after the disposal, so
inside the window. Match 200 shares. Cost £3,800. Proceeds 200 × £20 =
£4,000. Gain £4,000 − £3,800 = **£200**. Remaining disposal: 100 shares.
The 25 Jun shares do not enter the pool.

**Step 3 — pool.** Pool 1,000 shares / £10,000. Dispose 100 from the pool.
Allowable cost £10,000 × 100 / 1,000 = £1,000. Proceeds 100 × £20 =
£2,000. Gain £2,000 − £1,000 = **£1,000**.

**Total gain £400 + £200 + £1,000 = £1,600.**
Pool after: **900 shares, £9,000.**

Cross-check: proceeds £4,000 + £4,000 + £2,000 = £10,000; costs £3,600 +
£3,800 + £1,000 = £8,400; gain £10,000 − £8,400 = £1,600. ✓

## Expected engine output (exact, to the penny)

```json
{
  "case": "canary-same-day-in-30-day",
  "events": [
    {"date": "2026-06-10", "type": "SELL", "qty": 500, "price_pence": 2000},
    {"date": "2026-06-10", "type": "BUY", "qty": 200, "price_pence": 1800},
    {"date": "2026-06-25", "type": "BUY", "qty": 200, "price_pence": 1900}
  ],
  "opening_pool": {"qty": 1000, "cost_pence": 1000000},
  "expected": {
    "step1_same_day": {"qty": 200, "cost_pence": 360000, "gain_pence": 40000},
    "step2_30_day": {"qty": 200, "cost_pence": 380000, "gain_pence": 20000},
    "step3_pool": {"qty": 100, "cost_pence": 100000, "gain_pence": 100000},
    "total_gain_pence": 160000,
    "pool_after": {"qty": 900, "cost_pence": 900000}
  }
}
```

## Pass condition

The engine's output must match `expected` exactly, to the penny, on every
field. Any difference — a different total gain, a different split, a
different pool — is a fail, and the engine does not ship until it passes.
Tax is **not** computed here: this test is the matching layer only. Rates,
allowances and the 2024/25 split are separate tests (spec §13, Appendix C).

## Provenance

- Spec v1.1 §2.1–§2.3 (matching order), §13 (checklist), Appendices A–B.
- HMRC CG51560 / CG51555; HS284; CGT-for-Shares Toolkit (A9).
- Figures sheet 2026/27 is not needed for this test: no rate or allowance
  is used.
