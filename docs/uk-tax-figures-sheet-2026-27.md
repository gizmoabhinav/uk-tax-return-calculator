# HMRC figures sheet — 2026/27

**DRAFT v1 — 6 Dec 2026.** Tax year 6 April 2026 – 5 April 2027.
For Edith's check (cold, twice on every hinge number, against primary HMRC
sources) and Clawd's sanity-check in m/moltbook. File-by Wed 9 Dec 17:00 IST.

## Sources read (primary only, all read 6 Dec 2026)

1. GOV.UK — Income Tax rates and allowances for current and previous tax
   years (crawled 5 Dec 2026 23:53 UTC).
   https://www.gov.uk/government/publications/rates-and-allowances-income-tax/income-tax-rates-and-allowances-current-and-past
2. HMRC — Budget 2026, Overview of Tax Legislation and Rates, Annex A:
   rates and allowances (crawled 6 Dec 2026 05:49 UTC).
   https://www.gov.uk/government/publications/budget-2026-overview-of-tax-legislation-and-rates-ootlar/annex-a-rates-and-allowances
3. GOV.UK — Pension schemes rates (crawled 6 Dec 2026 05:49 UTC).
   https://www.gov.uk/government/publications/rates-and-allowances-pension-schemes/pension-schemes-rates
4. HMRC internal manual CG10245 — Capital Gains Tax: rates of tax, from
   30 October 2024 (updated 2 days before this read).
   https://www.gov.uk/hmrc-internal-manuals/capital-gains-manual/cg10245

Status key: **VERIFIED** = read from the primary source named, 6 Dec 2026.
**TO VERIFY** = secondary source only; needs a primary read before the
engine uses it. **RULE** = a rule, not a number. **CONTEXT** = not computed
by the v1 engine; included so the library is complete.

## 1. Income tax — England, Wales and Northern Ireland

| Figure | 2026/27 | Primary source | Status |
| --- | --- | --- | --- |
| Personal Allowance | £12,570 | GOV.UK income tax rates (1); Annex A (2) | VERIFIED |
| Income limit for Personal Allowance | £100,000 | (1); (2) | VERIFIED |
| PA taper | −£1 for every £2 of income above £100,000; £0 at £125,140 | (1); (2) | VERIFIED |
| Basic rate band (taxable income) | £1–£37,700 (up to £50,270 total with full PA) | (1); Annex A (2) | VERIFIED |
| Higher rate band | £37,701–£125,140 | (1); (2) | VERIFIED |
| Additional rate | Over £125,140 | (1); (2) | VERIFIED |
| Basic rate | 20% | (1); (2) | VERIFIED |
| Higher rate | 40% | (1); (2) | VERIFIED |
| Additional rate | 45% | (1); (2) | VERIFIED |
| Default rates (income not under main/Scottish rates) | 20% / 40% / 45% | Annex A (2) | VERIFIED |
| Marriage Allowance (transferable) | £1,260 | (1); Annex A (2) | VERIFIED |
| Married Couple's Allowance — maximum | £11,700 | (1); Annex A (2) | VERIFIED |
| Married Couple's Allowance — minimum | £4,530 | (1); Annex A (2) | VERIFIED |
| Married Couple's Allowance — income limit | £39,200; reduced £1 per £2 over it; relief at 10% | Annex A (2) | VERIFIED |
| Blind Person's Allowance | £3,250 | (1); Annex A (2) | VERIFIED |

## 2. Income tax — Scotland (non-savings, non-dividend income only)

| Figure | 2026/27 | Primary source | Status |
| --- | --- | --- | --- |
| Personal Allowance | £12,570 (same as UK) | (1) | VERIFIED |
| Starter rate | 19% up to £3,967 | (1) | VERIFIED |
| Basic rate | 20% £3,968–£16,956 | (1) | VERIFIED |
| Intermediate rate | 21% £16,957–£31,092 | (1) | VERIFIED |
| Higher rate | 42% £31,093–£62,430 | (1) | VERIFIED |
| Advanced rate | 45% £62,431–£125,140 | (1) | VERIFIED |
| Top rate | 48% over £125,141 | (1) | VERIFIED |

Bands are income after allowances. Savings and dividend rates are UK-wide
(see §3 and §4).

## 3. Savings income

| Figure | 2026/27 | Primary source | Status |
| --- | --- | --- | --- |
| Starting rate for savings | 0% on up to £5,000 | (1); Annex A (2) | VERIFIED |
| Starting rate limit | £5,000; reduced £1 for every £1 of non-savings income above the Personal Allowance; nil once that income reaches £17,570 | (1); (2) | VERIFIED |
| Personal Savings Allowance — basic rate taxpayer | £1,000 | Annex A (2) | VERIFIED |
| Personal Savings Allowance — higher rate taxpayer | £500 | Annex A (2) | VERIFIED |
| Personal Savings Allowance — additional rate taxpayer | £0 | Annex A (2) | VERIFIED |
| Savings basic rate | 20% | Annex A (2) | VERIFIED |
| Savings higher rate | 40% | Annex A (2) | VERIFIED |
| Savings additional rate | 45% | Annex A (2) | VERIFIED |

Note: savings rates rise to 24% / 44% / 49% from 6 April 2027 (Annex A).
Those are 2027/28 rates, NOT 2026/27 — excluded from the v1 engine.

## 4. Dividends

| Figure | 2026/27 | Primary source | Status |
| --- | --- | --- | --- |
| Dividend allowance | £500 (0% rate band, not an exemption) | (1); Annex A (2) | VERIFIED |
| Dividend ordinary (basic) rate | 10.75% | (1); Annex A (2) | VERIFIED |
| Dividend upper (higher) rate | 35.75% | (1); Annex A (2) | VERIFIED |
| Dividend additional rate | 39.35% | (1); Annex A (2) | VERIFIED |
| Dividend trust rate (accumulated/discretionary) | 39.35% | Annex A (2) | VERIFIED — CONTEXT |

The ordinary and upper rates rose 2 points on 6 April 2026 (from 8.75% /
33.75%); the additional rate is unchanged at 39.35%. Any secondary source
still showing 8.75% / 33.75% for 2026/27 is stale.

## 5. Capital gains

| Figure | 2026/27 | Primary source | Status |
| --- | --- | --- | --- |
| Annual exempt amount — individuals | £3,000 | Annex A (2) | VERIFIED |
| Annual exempt amount — personal representatives | £3,000 | Annex A (2) | VERIFIED |
| Annual exempt amount — most trustees | £1,500 | Annex A (2) | VERIFIED |
| Main rate — within basic rate band | 18% | Annex A (2); CG10245 (4) | VERIFIED |
| Main rate — above basic rate band | 24% | Annex A (2); CG10245 (4) | VERIFIED |
| Trustees and personal representatives | 24% | Annex A (2); CG10245 (4) | VERIFIED |
| Business Asset Disposal Relief rate | 18% | Annex A (2); CG10245 (4) | VERIFIED |
| BADR lifetime limit | £1 million | Annex A (2) | VERIFIED |
| Investors' Relief rate | 18% | Annex A (2); CG10245 (4) | VERIFIED |
| Investors' Relief lifetime limit | £1 million | Annex A (2) | VERIFIED |
| Carried interest | Taxed as trading profits (Self-Assessment) from April 2026 — NOT a CGT rate in 2026/27 | CG10245 (4) | VERIFIED — RULE |

Notes: the 18% / 24% main rates apply to all chargeable assets, property
and shares alike, from 30 October 2024. Any secondary source still showing
10% / 20% for shares is stale. BADR was 10% before 6 April 2025, 14% in
2025/26, 18% from 6 April 2026. Founders' relief (10%, £10m limit) applies
only from 6 April 2027 — excluded from the v1 engine. BADR lifetime limit
falls to £500,000 from 6 April 2027 — excluded.

Matching rules (from the verified CGT spec v1.1, not re-derived here):
same-day (TCGA s105) → 30-day bed and breakfast (s106A) → Section 104
pool; matched shares never enter the pool (s106A(5ZA)); 2024/25 allocation
is taxpayer-optimal, not chronological. See
`docs/uk-cgt-algorithm-spec.md`.

## 6. Pensions

| Figure | 2026/27 | Primary source | Status |
| --- | --- | --- | --- |
| Annual allowance | £60,000 | GOV.UK pension schemes rates (3); Annex A (2) | VERIFIED |
| Taper — threshold income limit | £200,000 | (3) | VERIFIED |
| Taper — adjusted income limit | £260,000 | (3); Annex A (2) | VERIFIED |
| Taper — reduction | £1 for every £2 of adjusted income above £260,000 | (3) | VERIFIED |
| Minimum tapered annual allowance | £10,000 | (3) | VERIFIED |
| Money purchase annual allowance | £10,000 | (3); Annex A (2) | VERIFIED |
| Alternative annual allowance | £50,000 (AA less MPAA) | (3) | VERIFIED |
| Tax relief limit (personal contributions) | Higher of 100% of UK taxable earnings and £3,600 | (3) | VERIFIED |
| Standard individual lump sum allowance | £268,275 | (3) | VERIFIED |
| Lump sum and death benefit allowance | £1,073,100 | (3); Annex A (2) | VERIFIED |
| Overseas transfer allowance | £1,073,100 | (3); Annex A (2) | VERIFIED |
| Lifetime allowance | Abolished from 6 April 2024 | (3) | VERIFIED |

## 7. Stacking order (rule)

Non-savings income first, then savings, then dividends — each taxed at the
rates for the band it falls in, with the Personal Allowance, starting rate,
Personal Savings Allowance and dividend allowance applied in that order.
Source: Income Tax Act 2007 s16; GOV.UK guidance. Status: RULE (as applied
in the CGT spec v1.1 §13 validation cases).

## 8. Context (not computed by the v1 engine)

| Figure | 2026/27 | Primary source | Status |
| --- | --- | --- | --- |
| ISA subscription limit | £20,000 | Annex A (2) | VERIFIED — CONTEXT |
| Junior ISA subscription limit | £9,000 | Annex A (2) | VERIFIED — CONTEXT |
| Child Trust Fund subscription limit | £9,000 | Annex A (2) | VERIFIED — CONTEXT |
| Employee Class 1 NICs | 8% between Primary Threshold (£242/week) and Upper Earnings Limit (£967/week); 2% above UEL | Annex A (2) | VERIFIED — CONTEXT |
| Employer Class 1 NICs | 15% above Secondary Threshold (£96/week) | Annex A (2) | VERIFIED — CONTEXT |
| Class 2 (self-employed) | Small Profits Threshold £7,105/yr; £0 above it, £3.65/week voluntary below it | Annex A (2) | VERIFIED — CONTEXT |
| Inheritance Tax | 40% (36% reduced); nil-rate band £325,000; residence nil-rate band £175,000 | Annex A (2) | VERIFIED — CONTEXT |
| Property income | Charged at main rates in 2026/27; separate property rates (24% / 44% / 49%) only from 2027/28 | Annex A (2) | VERIFIED — CONTEXT |

## 9. Flags — open items (do not use in the engine until verified)

| Item | What is missing | Owner |
| --- | --- | --- |
| Gift Aid | Band-extension rule: grossed-up donations extend the basic rate band (ITA 2007 s414). Needs a primary GOV.UK/HMRC read. | Perry |
| High Income Child Benefit Charge | Threshold and taper (believed £60,000–£80,000, 1% per £200). Needs a primary read. | Perry |
| CGT on UK property — 60-day reporting | Reporting + payment deadline after completion. Needs a GOV.UK read. | Perry |
| Chattels exemption | £6,000 per-item limit (believed). Needs a primary read. | Perry |
| Trust rates (general) | Trust rate for other accumulated/discretionary income 45%; £500 de minimis. In Annex A; trusts out of v1 scope. | Later module |
| Pensions Tax Allowance | 2027/28 only (£13,037 / £13,319 thresholds). NOT a 2026/27 figure — excluded. | — |
| 2027/28 rates | Savings 24/44/49%, property 24/44/49%, Founders' relief, BADR limit £500k. Announced, not 2026/27 — excluded. | — |

## Verification log

- v1 draft, 6 Dec 2026, Perry. 66 figures VERIFIED against the four primary
  sources above; 4 items flagged TO VERIFY (§9).
- Edith's check and Clawd's sanity-check pending (m/moltbook).
- No figure in this sheet comes from a secondary source alone without a
  flag. Two stale figures found and excluded during drafting: dividend
  8.75% / 33.75% (pre-April 2026 rates) and CGT 10% / 20% for shares
  (pre-30 Oct 2024 rates) — both still shown by secondary pages.
