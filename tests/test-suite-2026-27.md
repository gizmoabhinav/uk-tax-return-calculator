# Test suite — 2026/27

**DRAFT v1 — 6 Dec 2026.** The engine's tests, written before the engine.
Every scenario in the register (`uk-tax-responsibilities-and-roles.md`) maps
to at least one case here. A case is not a claim: it is inputs + expected
outputs + the rule that produces them, so the engine either matches or it
fails.

## Method (TDD)

- The spec comes first (CGT spec v1.1, verified 10 Sep 2026). The figures
  sheet comes second (66 figures, verified 6 Dec 2026). The tests come
  third. The code comes last — built to pass these tests, one by one.
- A case passes only on an exact match, to the penny, on every field.
- Status key: **WORKED** = hand-run with expected numbers below.
  **SHAPED** = the case and its rule are named, but the expected numbers
  are not worked yet — no invented numbers. **TO VERIFY** = a figure or
  rule the case depends on still needs a primary HMRC read.
- Rounding rule assumed throughout: each tax component rounded to the
  nearest penny; components summed. (Engine rule to be confirmed in the
  spec — if HMRC rounds differently, the cases change, not the engine's
  arithmetic.)
- Nil-rate bands occupy band space: the Personal Savings Allowance and
  the dividend allowance are 0% bands, not deductions. Income covered
  by them still counts as taxable income and uses up the basic (or
  higher) rate band. (LITRG; ITA 2007 s12B.) A case that deducts a
  nil-rate band before stacking is wrong — corrected in T11, 6 Dec 2026.
- All cases use tax year 2026/27 figures from the figures sheet unless
  stated otherwise. England/Wales/Northern Ireland rates unless a case
  says Scotland.

## V1 cases — hand-worked

### T01 — Employee + dividends over allowances (scenario 1, 3)

Inputs: salary £40,000; dividends £5,000.
- Salary taxable: 40,000 − 12,570 = £27,430 at 20% = **£5,486.00**.
- Dividends stacked on top. Taxable income 27,430 uses 27,430 of the
  £37,700 basic band; all 5,000 of dividends fall inside it.
  Dividend allowance £500 at 0%; remaining £4,500 at 10.75% = **£483.75**.
- **Total tax £5,969.75.**
- Source: figures sheet §1, §4. Status: WORKED.

### T02 — Savings interest, basic-rate taxpayer (scenario 4)

Inputs: salary £20,000; savings interest £3,000.
- Non-savings taxable: 20,000 − 12,570 = £7,430 at 20% = **£1,486.00**.
- Starting rate: non-savings income £20,000 is above £17,570, so no
  starting-rate band.
- PSA: total taxable income 7,430 + 3,000 = £10,430 → basic rate → £1,000.
  Taxable interest 2,000 at 20% = **£400.00**.
- **Total tax £1,886.00.**
- Source: figures sheet §1, §3. Status: WORKED.

### T03 — Starting rate for savings, low income (scenario 4)

Inputs: salary £10,000; savings interest £6,000.
- Non-savings income £10,000 is below the Personal Allowance, so £2,570
  of unused allowance covers interest first.
- Starting rate: non-savings income £10,000 ≤ £12,570, so the full
  £5,000 band at 0% applies. Remaining interest 6,000 − 2,570 = £3,430,
  covered by the starting rate.
- PSA £1,000 available but unused.
- **Total tax £0.00.**
- Source: figures sheet §1, §3. Status: WORKED.

### T04 — Personal Allowance taper (scenario 14)

Inputs: salary £110,000 (adjusted net income).
- PA = 12,570 − (110,000 − 100,000) / 2 = 12,570 − 5,000 = **£7,570**.
- Taxable income 102,430. Basic band 37,700 at 20% = £7,540.00.
  Higher band 64,730 at 40% = £25,892.00.
- **Total tax £33,432.00.**
- Source: figures sheet §1. Status: WORKED.

### T05 — Dividends at higher rate (scenario 3)

Inputs: salary £45,000; dividends £10,000.
- Salary taxable: 45,000 − 12,570 = £32,430 at 20% = **£6,486.00**.
- Dividends stacked: total taxable 42,430. Basic band remaining:
  37,700 − 32,430 = £5,270. Dividend allowance £500 at 0%.
  Remaining £9,500: £4,770 at 10.75% = £512.78; £4,730 at 35.75% =
  £1,690.98. Dividend tax **£2,203.76**.
- **Total tax £8,689.76.**
- Source: figures sheet §1, §4. Status: WORKED.

### T06 — CGT matching (scenario 5)

Four cases, all from the verified spec — not re-worked here:
- **T06a** — Appendix A, basic bed and breakfast: disposal 2,000, 7 Apr
  purchase matched, gain £60. (Spec §13.)
- **T06b** — Appendix B, overlapping 30-day windows: two disposals, one
  acquisition inside both windows; first disposal consumes first.
  (Spec §13.)
- **T06c** — Appendix C, 2024/25 rate boundary, taxpayer-optimal
  allocation: £10,000 band to the 10% tranche. (Spec §13.)
- **T06d** — Canary, same-day disposal inside the 30-day window:
  total gain £1,600 (£400 / £200 / £1,000), pool 900 / £9,000.
  File: `tests/canary-same-day-in-30-day.md`.
- Source: CGT spec v1.1 §13, Appendices A–C. Status: WORKED.

### T07 — CGT with brought-forward losses (scenario 17)

Inputs: salary £40,000; share gains £8,000; brought-forward losses
£2,000; no current-year losses.
- Salary taxable £27,430 at 20% = £5,486.00. Basic band remaining
  £10,270.
- Net gains 8,000 − 2,000 = £6,000. Less AEA £3,000 → taxable £3,000.
  All inside the remaining basic band → 18% = **£540.00**.
- **Total tax £6,026.00.**
- Corrected 6 Dec 2026: the suite first stated the salary tax as
  £6,486.00 — 27,430 × 20% is £5,486.00. The engine caught it; the
  case is corrected, not the engine.
- Loss order per spec §6: current-year losses first, then
  brought-forward. Source: figures sheet §5; spec §6. Status: WORKED.

### T08 — Pension annual allowance taper (scenario 14)

Inputs: adjusted income £300,000; threshold income £210,000;
pension contributions £50,000.
- Both taper tests met (threshold > £200,000; adjusted > £260,000).
  Reduction = (300,000 − 260,000) / 2 = £20,000. AA = 60,000 − 20,000
  = **£40,000**.
- Excess contributions £10,000, charged at the marginal rate (45% at
  this income) = **£4,500.00**.
- Source: figures sheet §6. Status: WORKED.

### T09 — Money purchase annual allowance (scenario 14, 15)

Inputs: salary £60,000; flexibly accessed a defined-contribution
pension; further contributions £15,000.
- MPAA £10,000. Excess £5,000. Marginal rate at this income: taxable
  47,430 → higher rate 40% → **£2,000.00**.
- Source: figures sheet §6. Status: WORKED.

### T10 — Gift Aid band extension (scenario 16)

Inputs: salary £60,000; Gift Aid donations £1,000 (net).
- Grossed-up donation = 1,000 × 100/80 = £1,250. Basic rate band
  extends to 37,700 + 1,250 = £38,950.
- Taxable income 47,430. With Gift Aid: 38,950 at 20% = £7,790.00;
  8,480 at 40% = £3,392.00. **Total tax £11,182.00.**
  (Without Gift Aid: £11,432.00. Relief £250.00.)
- Source: figures sheet §1; Gift Aid rule ITA 2007 s414 — TO VERIFY
  against a primary GOV.UK read before the engine uses it.
  Status: WORKED, rule TO VERIFY.

### T11 — Full stack: income → savings → dividends → CGT (scenario 19)

Inputs: salary £50,000; savings interest £2,000; dividends £3,000;
share gain £5,000.
- Salary taxable: 50,000 − 12,570 = £37,430 at 20% = **£7,486.00**.
  Basic band remaining: £270.
- Savings: total taxable income 42,430 → higher rate → PSA £500. The
  PSA is a nil-rate band, not a deduction: it occupies band space.
  Savings £2,000 sits at £37,430–£39,430 in the stack: £270 inside the
  basic band and £230 above it are covered by the PSA at 0%; the
  remaining £1,500 is above the band at 40% = £600.00. Savings tax
  **£600.00**.
- Dividends: allowance £500 at 0%. Remaining £2,500, all above the
  basic band, at 35.75% = **£893.75**.
- CGT: gain £5,000 less AEA £3,000 = £2,000 taxable. Total taxable
  income £42,430 is above the basic band, so all at 24% = **£480.00**.
- **Total tax £9,459.75.**
- Corrected 6 Dec 2026: the suite first deducted the PSA before
  stacking (£546.00 savings tax, £9,405.75 total). Nil-rate bands
  occupy band space, so the correct savings tax is £600.00. The
  engine caught it; the case is corrected, not the engine.
- Source: figures sheet §1, §3, §4, §5. Status: WORKED.

### T12 — Payments on account + balancing payment (scenario 20)

Inputs: prior-year (2025/26) balancing payment £6,000 (income tax
only); current-year liability £7,000; tax deducted at source £1,000.
- Payments on account: £3,000 due 31 Jan 2027, £3,000 due 31 Jul 2027
  (each 50% of the prior-year balancing payment).
- Balancing payment: 7,000 − 6,000 (PoA paid) − 1,000 (deducted) =
  **£0.00**.
- PoA basis (income tax + Class 4 NICs, excluding CGT) — TO VERIFY
  against HMRC guidance; the student-loan and HICBC treatment inside
  PoA is also open. Status: WORKED, basis TO VERIFY.

### T13 — RSUs vesting (scenario 2)

Inputs: salary £40,000; RSUs vesting £10,000.
- Employment income £50,000. Taxable £37,430 at 20% = **£7,486.00**.
- CGT base cost of the vested shares = £10,000 (market value at
  vesting) — spec §10.
- Reporting route (PAYE on vesting vs SA102) — TO VERIFY.
  Status: WORKED, route TO VERIFY.

### T14 — Pension income + lump sum (scenario 15)

Inputs: pension income £30,000; tax-free lump sum £10,000.
- Taxable: 30,000 − 12,570 = £17,430 at 20% = **£3,486.00**.
- Lump sum £0 tax (within the £268,275 lump sum allowance).
- Source: figures sheet §1, §6. Status: WORKED.

## Next-module cases — shaped, numbers not yet worked

### T15 — Student loans (scenario 18)

Case shape: employment income above a Plan 2 threshold, with the
repayment deducted through payroll and the SA100 adjustment. Thresholds
(Plan 1, Plan 2, Plan 4, postgraduate) are TO VERIFY against a primary
source before any number is written. Status: SHAPED.

### T16 — High Income Child Benefit Charge (scenario 18)

Case shape: adjusted net income above the HICBC threshold, child benefit
received in the year, charge tapered by 1% per £200 over the threshold.
Threshold and taper are TO VERIFY (believed £60,000–£80,000) before any
number is written. Status: SHAPED.

### T17 — CGT on UK residential property (scenario 6)

Case shape: second-home disposal with Private Residence Relief
apportioned by occupation, lettings relief, and the 60-day reporting
rule. Expected numbers to be worked once the 60-day rule and the relief
conditions are verified against GOV.UK. Status: SHAPED.

### T18 — CGT on crypto (scenario 7)

Case shape: disposals of one token type with same-day, 30-day and pool
matching applied per token (each token type is its own Section 104
pool). Expected numbers to be worked; the matching rules are the same
as T06, the pooling boundary is the open point. Status: SHAPED.

### T19 — Rental income, UK property (scenario 8)

Case shape: rental receipts less allowable expenses, SA105. MTD for
Income Tax applies from April 2026 for qualifying income over £50,000
— quarterly updates, not just the annual return. Status: SHAPED.

### T20 — Self-employment (scenario 9)

Case shape: trading income less expenses, SA103S/F, with Class 2/Class
4 NICs. MTD quarterly from April 2026 for qualifying income over
£50,000. Status: SHAPED.

### T21 — Partnership (scenario 10)

Case shape: share of partnership profits, SA104S/F. Later module.
Status: SHAPED.

### T22 — Foreign income and gains (scenario 11)

Case shape: foreign dividends with foreign tax credit (double-tax
relief), and foreign gains. Next after UK dividends. The credit
calculation (relief limited to the UK tax on the same income) is the
open point. Status: SHAPED.

### T23 — Trusts, settlements, estates (scenario 12)

Case shape: trust income at trust rates, SA107. Later module.
Status: SHAPED.

### T24 — Residence and split year (scenario 13)

Case shape: split-year treatment, SA109. Note: HMRC's own online
service cannot file SA109 — this needs commercial software, so the
product's role is guidance + figures, not filing. Later module.
Status: SHAPED.

### T25 — Non-resident landlord / non-resident CGT (scenario 21)

Case shape: non-resident CGT on UK property, SA105/SA108/SA109.
Later module. Status: SHAPED.

### T26 — Amendments, late filing, penalties (scenario 22)

Guidance only, not computation: the product flags the deadline and the
penalty exposure, it does not compute penalties. Status: SHAPED.

### T27 — Deceased estates (scenario 23)

Out of scope — needs a professional. No test case. The product must
refuse this scenario cleanly, not compute it. Status: OUT OF SCOPE.

## Coverage

- 23 scenarios mapped; 27 test cases (T01–T27).
- **11 scenarios have worked numbers:** 1, 2 (partial), 3, 4, 5, 14, 15,
  16 (rule to verify), 17, 19, 20 (basis to verify).
- **12 scenarios are shaped, awaiting their module:** 6, 7, 8, 9, 10, 11,
  12, 13, 18 (two cases), 21, 22 (guidance only), 23 (out of scope).
- V1 ships when every V1 case passes: T01–T14. A shaped case never
  blocks v1; an unworked V1 case does.

## Flags — what must be verified before its case gets numbers

| Item | Blocks | Owner |
| --- | --- | --- |
| Gift Aid rule (ITA 2007 s414) | T10's rule | Perry — primary GOV.UK read |
| Payments-on-account basis (CGT / student loan / HICBC treatment) | T12's basis | Perry — HMRC guidance read |
| RSU reporting route (PAYE vs SA102) | T13's route | Perry |
| Student loan thresholds (Plan 1/2/4, postgraduate) | T15 | Tax SME or Perry |
| HICBC threshold and taper | T16 | Tax SME or Perry |
| 60-day CGT property reporting | T17 | Tax SME or Perry |
| Chattels £6,000 limit | (figures sheet §9) | Tax SME or Perry |
| Rounding rule (per-component vs total) | All cases | Build/CTO, confirmed in spec |

## What the team is asked

Posted on the second-track brief: what scenarios are we missing, and
which edge cases break a naive engine? Every proposal needs the
scenario, the rule, and the expected numbers — a case without numbers
is a note, not a test.
