# UK Share Capital Gains Tax — Algorithm Specification
### For individual investors · broker reports from Charles Schwab, Trading 212, InvestEngine
### Version 1.1 — 10 September 2026 — Status: INDEPENDENTLY VERIFIED against primary sources (see verification report); residual uncertainties listed in §14

> **Purpose.** This document is a programmer-facing specification for a UK tax calculator app. It is **not** code. It is **not** tax advice. Every rule below cites its authority. Anything not verified to primary legislation or HMRC guidance is marked **[NEEDS VERIFICATION]** or **[ASSUMPTION]** — the app must surface these flags to the user, never silently resolve them.
>
> **Scope.** Ordinary shares (listed), same class, one beneficial owner, one legal capacity (general investment accounts). Capital gains only for the matching engine; dividends/interest handled as a separate income module.
>
> **Out of scope for v1** (must be detected and excluded/flagged, not processed as ordinary shares): ISAs/pensions (exempt), CFDs/spread bets/options/futures, bonds and gilts (different rules; QCBs exempt), offshore funds (may be taxed as income under offshore fund rules), EIS/SEIS/VCT shares (reliefs and loss relief), investment trusts vs unit trusts are fine as shares, unlisted shares (different loss and relief rules), connected-person transfers, non-UK residents (treaty residence, temporary non-residence rules), and any event the parser cannot classify with confidence.

**Primary authorities relied on (all accessed 10 Sep 2026):**

| # | Authority | What it establishes |
|---|-----------|---------------------|
| A1 | TCGA 1992 s104 — [legislation.gov.uk/ukpga/1992/12/section/104](https://www.legislation.gov.uk/ukpga/1992/12/section/104) | Section 104 pooling: same-class shares = single asset; equal-proportion cost apportionment on part-disposals |
| A2 | TCGA 1992 s105 — [legislation.gov.uk/ukpga/1992/12/section/105](https://www.legislation.gov.uk/ukpga/1992/12/section/105) | Same-day identification rule |
| A3 | TCGA 1992 s105A/B | Election for employee-scheme shares — **out of scope** unless user explicitly elects |
| A4 | TCGA 1992 s106A — [legislation.gov.uk/ukpga/1992/12/section/106A/2011-05-27](https://www.legislation.gov.uk/ukpga/1992/12/section/106A/2011-05-27) | 30-day "bed and breakfast" rule: disposal order, window, acquisition order, capacity separation, non-residence carve-out, s106A(5ZA) exclusion from s104 |
| A5 | TCGA 1992 s122 — [legislation.gov.uk/ukpga/1992/12/section/122](https://www.legislation.gov.uk/ukpga/1992/12/section/122) + HMRC CG57835 | Small capital distributions: not treated as disposals; deducted from allowable cost; "small" = ≤5% of holding value or ≤£3,000 |
| A6 | TCGA 1992 s35/s37/s38 — [s38](https://www.legislation.gov.uk/ukpga/1992/12/section/38) | Allowable expenditure: acquisition cost + incidental costs of acquisition and disposal |
| A7 | HS284 (2024) — [gov.uk …/hs284-shares-and-capital-gains-tax-2024](https://www.gov.uk/government/publications/shares-and-capital-gains-tax-hs284-self-assessment-helpsheet/hs284-shares-and-capital-gains-tax-2024) | HMRC's official individual order: same-day → 30-day → Section 104; pool formula; rights/bonus issues can be reorganisations |
| A7b | HMRC CGT-for-Shares Toolkit 2018–19 — [assets.publishing.service.gov.uk …/CGT_Shares.pdf](https://assets.publishing.service.gov.uk/media/5c94deb4e5274a48ec3f0af0/CGT_Shares.pdf) | "From 6 April 2008, Indexation Allowance has been abolished" for individuals |
| A8 | HMRC CG51560 — [gov.uk/hmrc-internal-manuals/capital-gains-manual/cg51560](https://www.gov.uk/hmrc-internal-manuals/capital-gains-manual/cg51560) + CG51555 — [cg51555](https://www.gov.uk/hmrc-internal-manuals/capital-gains-manual/cg51555) | "Share identification rules for capital gains tax from 6.4.2008": the 'same day' and 'bed and breakfast' identification rules; CG51555 gives the four-step identification order. (CG51610's ten-day rule is corporation-tax-only — must not leak into the individual engine.) |
| A9 | HMRC CGT-for-Shares Toolkit — [assets.publishing.service.gov.uk … CGT-for-Shares-Toolkit-2020-Revised.pdf](https://assets.publishing.service.gov.uk/media/5ec4e5d7e90e071e2cbea33f/CGT-for-Shares-Toolkit-2020-Revised.pdf) | Worked B&B example (matched shares "do not enter the pool"); Ms Davy example with two disposals |
| A10 | HMRC CG25391 — [gov.uk …/cg25391](https://www.gov.uk/hmrc-internal-manuals/capital-gains-manual/cg25391) + BIM39575 — [bim39575](https://www.gov.uk/hmrc-internal-manuals/business-income-manual/bim39575) | FX: *"convert each separate entry for the computation into sterling using the spot rate applying at the date that part of the transaction occurred"* (CG25391). Per BIM39575 (following *Bentley v Pike*): foreign-currency acquisition cost translated at the rate applying at the date of acquisition; disposal proceeds at the rate appropriate to the time of disposal. Compute the sterling gain from the sterling legs — never compute the gain in foreign currency and translate the net (correct inference from "each separate entry", not a quoted sentence). |
| A11 | HMRC CG25393 — [gov.uk …/cg25393](https://www.gov.uk/hmrc-internal-manuals/capital-gains-manual/cg25393) | Spot-rate conversion confirmation |
| A12 | GOV.UK CGT guidance — [gov.uk/capital-gains-tax](https://www.gov.uk/capital-gains-tax) | Loss ordering: in-year losses first (before annual exempt amount), then brought-forward losses; 4-year claim deadline for losses |
| A13 | GOV.UK "Capital Gains Tax rates and allowances" — [gov.uk/guidance/capital-gains-tax-rates-and-allowances](https://www.gov.uk/guidance/capital-gains-tax-rates-and-allowances) | **Primary source** for all AEA years and rate periods: AEA £6,000 (2023/24), £3,000 (2024/25, 2025/26, 2026/27); share CGT rates 10%/20% (2023/24), 10%/20% before 30 Oct 2024 then 18%/24% "on or after 30 October 2024" (2024/25), 18%/24% (2025/26, 2026/27). Statutory anchor for the 30-Oct-2024 change: FA2025 s7(3). |
| A14 | GOV.UK "Income Tax rates and allowances" — [gov.uk/government/publications/rates-and-allowances-income-tax/income-tax-rates-and-allowances-current-and-past](https://www.gov.uk/government/publications/rates-and-allowances-income-tax/income-tax-rates-and-allowances-current-and-past) + FA2023 s5 | Basic-rate band £37,700 / higher-rate threshold £50,270 (with full personal allowance) frozen for 2023/24–2026/27 (fixed through 2027/28). |

---

## 0. Data model and global conventions

### 0.1 Identity key (never match on ticker alone)
Every holding bucket is keyed by the tuple:

```
(owner_id, legal_capacity, company_or_security_id, share_class)
```

- `legal_capacity`: personal GIA, joint account (share per owner), bare trust, etc. **Do not mix capacities** — required by s106A(3), and same-day/s104 likewise operate per person per capacity. **[ASSUMPTION — legislatively implied but verify per-capacity pooling for s104 against CG manual before build.]**
- `company_or_security_id`: resolve broker tickers/ISINs/CUSIPs to a canonical security. Same class in the same company pools together (A1, A7).
- Different share classes (e.g. Alphabet A vs C, preference vs ordinary) are **separate buckets**.

### 0.2 Event sourcing
Parse every broker report into one canonical, chronological **event stream** before any tax logic:

| Event type | Meaning |
|---|---|
| `BUY` | acquisition: date, quantity, gross cost in trade currency, fees, FX rate→GBP |
| `SELL` | disposal: date, quantity, gross proceeds in trade currency, fees, FX rate→GBP |
| `SPLIT` / `CONSOLIDATION` | quantity-only reorganisation |
| `BONUS_ISSUE` | quantity-only reorganisation (no cost) |
| `RIGHTS_ISSUE` | reorganisation: new shares + subscription cost |
| `RIGHTS_SOLD` | disposal of nil-paid rights (may be part-disposal or small-distribution treatment) |
| `SCRIP_DIVIDEND` | income event + acquisition at statutory value |
| `CASH_DIVIDEND` | **income module only** — never enters CGT engine |
| `CAPITAL_DISTRIBUTION` | s122 candidate |
| `RSU_VEST` | employment-income event + acquisition at taxable value |
| `TRANSFER_IN` / `TRANSFER_OUT` | inter-spouse (no gain/no loss) or inter-account moves |
| `CORP_ACTION_UNKNOWN` | parser could not classify → **hard stop, user must classify** |

**Rule 0.2.1 — Combine brokers first.** A disposal at one broker matches acquisitions at another (Schwab sale ↔ Trading 212 repurchase). All events from all accounts/capacities feed one engine; capacities stay segregated inside it.

**Rule 0.2.2 — ISA/pension events** are parsed and retained as excluded audit records but **never** enter matching or pools. Exception: see §11 Bed-and-ISA flag.

### 0.3 Dates, money, precision
- Dates are calendar dates (no intraday ordering). **All same-date events aggregate** (§2.1).
- Convert every monetary leg to GBP at event time, before matching (A10).
- Internal precision: keep ≥6 decimal places (quantities and unit costs); round only at report-defined points (recommend: round final per-disposal gain/loss to whole pence; gains totals to whole pounds for the SA return — **[NEEDS VERIFICATION]** whether HMRC expects rounding per computation or only on the return).
- Never reuse an acquisition quantity once consumed. Every match writes an audit record.

---

## 1. FX conversion

1.1. Acquisition cost in GBP = foreign gross cost × spot rate on **acquisition date** + GBP-denominated fees (A10).
1.2. Disposal proceeds in GBP = foreign gross proceeds × spot rate on **disposal date** − GBP-denominated fees (A10).
1.3. Compute the sterling gain from the sterling legs; do **not** compute the gain in foreign currency and translate the net (A10).
1.4. Rate source hierarchy **[NEEDS VERIFICATION — not yet sourced to HMRC]**:
  a. Actual broker conversion rate where a real currency conversion occurred on the event date (arguably most accurate — confirm with accountant);
  b. else Bank of England daily spot rate for the event date;
  c. **[OPEN]** weekend/public-holiday treatment (previous business day? HMRC published monthly rates?) — flag in output which rule was applied.
1.5. Stamp duty reserve tax / PTM levy / FX fees charged by the broker are incidental acquisition/disposal costs (see §4).

---

## 2. Share identification engine (the matching order)

For **each disposal**, identify the shares disposed of in this strict order (A4, A7). The engine processes **all events in global date order**; acquisitions enter the system on their acquisition date and disposals consume them per the rules below.

### 2.1 Step 1 — Same-day matching (TCGA 1992 s105; A2, A8)
- All same-class acquisitions by the same person in the same capacity **on the disposal date** are aggregated into **one** same-day acquisition transaction: `Q_acq`, total allowable cost `C_acq`.
- All same-class disposals by that person/capacity **on that date** aggregate into one disposal transaction: `Q_dis`, total net proceeds `P_dis`.
- Match `Q_match = min(Q_acq, Q_dis)`.
- Unit cost for the match = `C_acq / Q_acq`; matched proceeds = `P_dis × (Q_match / Q_dis)`. Gain/loss on the match = matched proceeds − matched cost.
- Excess disposal (`Q_dis − Q_match`) proceeds to Step 2. Excess acquisition (`Q_acq − Q_match`) is **not** available to Step 2 (Step 2 covers acquisitions **after** the disposal date only — A4 s106A(5)); the excess is held back and may be claimed by *earlier* disposals' Step-2 matches (CG51560: surplus added to the s104 holding *"unless they are identified with disposals under the 'bed and breakfast' rule"*), otherwise it proceeds to pool treatment per §2.4.

### 2.2 Step 2 — 30-day "bed and breakfast" matching (TCGA 1992 s106A; A4)
Apply to the unmatched remainder of the disposal, `Q_rem`:

1. **Disposal ordering:** where several disposals occur, earlier-dated disposals are processed (and matched) before later-dated ones — s106A(4).
2. **Window:** only acquisitions on dates **disposal_date + 1 … disposal_date + 30** (calendar days) qualify — s106A(5). Same-day acquisitions were dealt with in Step 1.
3. **Acquisition ordering within the window:** earlier acquisitions are matched before later ones — s106A(5)(b).
4. **No double-use:** an acquisition quantity already consumed (by same-day matching or by an earlier disposal's 30-day match) is unavailable. Maintain a ledger of `unmatched_quantity` per acquisition lot.
5. **Residence/capacity filters:** exclude acquisitions made while the disposer was non-UK-resident / treaty non-resident (s106A(5A)); never match across legal capacities (s106A(3)).
6. **Effect of a match:** the matched quantity is identified with that acquisition (gain/loss = apportioned proceeds − apportioned acquisition cost incl. fees). The matched acquisition quantity **does not enter the Section 104 pool** — s106A(5ZA), confirmed by the HMRC toolkit example (A9).
7. **Overlapping windows:** because disposals are processed earliest-first and each consumes window acquisitions earliest-first, a later disposal can only use window acquisitions not already consumed by an earlier disposal. Worked example in Appendix B.

### 2.3 Step 3 — Section 104 pool (A1, A7)
Any disposal quantity still unmatched after Steps 1–2 is matched to the Section 104 holding:

```
allowable_cost = pool_cost_before × (Q_matched_from_pool / pool_quantity_before)
gain_or_loss   = apportioned_net_proceeds − allowable_cost
pool_quantity  -= Q_matched_from_pool
pool_cost      -= allowable_cost
```

- If the disposal empties the pool, allocate the entire remaining `pool_cost` (do not leave dust from rounding — force to zero).
- Cost apportionment is **by share quantity, never by market value** (A1 s104(2); A7).
- **No indexation allowance** for disposals after 5 April 2008 (A7).

### 2.4 Pool entry timing (critical — prevents premature pooling)
- An acquisition's unmatched quantity enters the Section 104 pool **only once it can no longer be claimed by any disposal's Step 1 or Step 2**.
- Same-day: quantities are known same-day — settle Step 1 immediately. The excess same-day acquisition is **held back** (not pooled immediately): it may still be claimed by *earlier* disposals' Step-2 matches, since an acquisition on date D falls within the 30-day window of any disposal dated D−30 … D−1 (CG51560: surplus added to the s104 holding *"unless they are identified with disposals under the 'bed and breakfast' rule"*). Pool it only once no earlier disposal can claim it.
- 30-day window: an acquisition dated D can be claimed by any disposal dated D−30 … D−1. Therefore **do not pool an acquisition until all disposals dated up to and including (acquisition_date − 1)… more precisely, until every disposal with date in [acquisition_date − 30, acquisition_date − 1] has been processed**.
- **Implementation:** process events in date order; maintain a pending-acquisitions buffer. An acquisition dated D is released into the pool only when the engine's processing date advances past D **and** every disposal with date ≥ D−30 and ≤ D has been processed. In practice with date-ordered processing: when you reach processing date T, release into the pool all buffered acquisitions with date < T−30? No — simpler correct rule: **release acquisition dated D into the pool at the moment you begin processing disposals dated D+1… i.e. only after all disposals with date ≤ D have been processed AND all disposals in (D−30, D] — which is the same set.** Cleanest: process strictly date-by-date; at each date T: first settle that date's disposals' Steps 1–2 against acquisitions dated ≤ T+30 known so far **[ASSUMPTION — see flag]**, then release into the pool acquisitions dated ≤ T−30 that have never been matched.
  - **[NEEDS VERIFICATION]** The exact statutory/operational formulation of pool-entry timing for unmatched future acquisitions. The rule above is the programmer's safe interpretation: never pool an acquisition while any unprocessed disposal could still claim it under Step 1 or 2. Cross-check against HMRC CG51500 examples before build.
- Bed-and-ISA repurchases and any acquisition already fully consumed never enter the pool.

### 2.5 The "later acquisitions" tail
HS284 states that if Steps 1–3 do not exhaust the disposal, remaining shares are identified with **later acquisitions, earliest first**. The HMRC manual attributes this tail to **s105(2)**, not s106A(6) (CG51555 step 4) — reconcile against the current statute text before build; s106A(9) independently confirms the tail is narrow. In ordinary broker data this branch should almost never trigger (it implies disposing of shares not yet acquired, e.g. short positions — out of scope for v1; raise as an exception).

---

## 3. Section 104 pool mechanics (summary of §2.3 + adjustments)

- Pool state per identity key: `(quantity, allowable_cost_gbp)`.
- Inflows: unmatched acquisitions (§2.4), rights-issue subscriptions (§5.3), reorganisation-adjusted cost (no quantity-only cost change for splits/bonus).
- Outflows: Step 3 disposals (§2.3), small-distribution cost deductions (§5.5).
- Bonus issues and splits change quantity only; total pool cost unchanged.
- Takeovers/mergers: placeholder — **flag for manual treatment** (share-for-share reorganisations under ss135–136 have their own no-disposal rules; cash boot can trigger part-disposal).

---

## 4. Allowable expenditure (TCGA 1992 ss37–38; A6)

**Allowable on acquisition:** purchase price (sterling-translated) + broker commission + stamp duty/SDRT + PTM levy + any non-recoverable FX fee.
**Deductible from proceeds on disposal:** broker commission + any disposal fees.
**Not allowable:** interest on money borrowed to buy the shares — TCGA 1992 **s38(3)**: *"Except as provided by section 40, no payment of interest shall be allowable under this section."* (The s40 carve-out is companies-only and inoperative post-1-Apr-1996, so for individuals: no interest allowable, full stop.) Nominal account charges not linked to the transaction are also excluded.
**Market-value substitution:** gifts, transfers to connected persons, and disposals not at arm's length are deemed at market value — **v1: flag, do not auto-value**.

## 5. Corporate actions and distributions

### 5.1 Stock splits and consolidations
Quantity-only adjustment to the pool (and to any pending-acquisition lots): `quantity ×= split_ratio`. Total allowable cost unchanged. Unit cost rebases automatically. **Never** treat as a disposal.

### 5.2 Bonus (scrip/capitalisation) issues — distinguished from scrip *dividends*
- New shares issued for no payment: increase pool quantity, no new cost (reorganisation treatment per HS284, A7).
- **Distinguish** from a formal scrip dividend (§5.4), which is income with a statutory cash-equivalent cost.

### 5.3 Rights issues (A7: may be a share reorganisation, not an ordinary acquisition)
- Rights **exercised**: new shares + subscription money join the existing holding as a reorganisation (ss126–136 TCGA territory) — add quantity and subscription cost to the pool (or pending lot), do **not** run them through same-day/30-day matching as independent acquisitions. **[NEEDS VERIFICATION against HS285/CG52000 — the reorganisation boundary for partly-paid/nil-paid rights.]**
- Rights **sold/renounced**: this is a disposal of the rights. Treatment branches:
  - If proceeds are **small** (≤5% of the shareholding value at the time, or ≤£3,000 — A5/CG57835): not a disposal; deduct proceeds from the pool's allowable cost. The taxpayer may alternatively **prefer disposal treatment** (CG57838: *"Any direction by the Inspector under Section 122(2) can be ignored if the taxpayer would prefer to treat a small capital distribution as a disposal"* — this is an informal preference, not a formal time-limited election; note the trade-off: disposal treatment consumes only a proportion of cost but **does** use annual exempt amount). Surface this choice to the user.
  - Otherwise: part-disposal of the holding with **market-value apportionment** — `allowable_cost = pool_cost × proceeds / (proceeds + market value of retained shares)` (CG57857 worked example: `£32,000 × £3,500/(£3,500+£53,500) = £1,964`). Apportion rateably across multiple classes (CG57855); a purchaser of nil-paid rights adds the rights cost to the share cost (s43).
- Fractional cash in lieu of shares on a reorganisation: same small-distribution logic.

### 5.4 Stock dividends (scrip) vs DRIPs vs cash dividends
- **Cash dividend (including one used by an automatic dividend-reinvestment plan / DRIP):** income module only. A DRIP purchase is a **new ordinary acquisition** (a `BUY` at the reinvested amount) — it fully participates in same-day/30-day/pool matching.
- **Formal stock dividend ("scrip dividend" is the colloquial/issuer term for the same thing — CG58750 acknowledges both; the app standardises on "stock dividend (scrip)"):** generally dividend **income**; CGT base cost of the new shares = the statutory "cash equivalent" (or market value in some circumstances) via TCGA s142 + ITTOIA ss410–412; the new shares are an acquisition that participates in matching (CG58750). **[NEEDS VERIFICATION — issuer-circular practice on the market-value substitution point (R9); keep flagged.]** The app must classify stock-dividend events distinctly from bonus issues and DRIPs, and flag the base-cost basis used.
- **Ordinary cash dividends are never disposal proceeds and never reduce CGT base cost.**

### 5.5 Small capital distributions (TCGA 1992 s122; CG57835 — A5)
- A capital distribution that is **small** (≤5% of the shareholding's value immediately before the distribution, **or** ≤£3,000 regardless of percentage — CG57835) is **not treated as a disposal**.
- Deduct the full amount from the pool's allowable cost (do not apportion).
- Does not consume any of the annual exempt amount (CG57835).
- **Boundary (distribution ≥ pool cost):** when the allowable expenditure is less than the distribution, **s122(2) is disapplied entirely** — the default is a normal s122(1) part-disposal with attributable base cost. Alternatively the recipient may use the **s122(4)(b) shortcut**: gain = distribution − expenditure, with the expenditure extinguished for all future occasions. (Note: s122(4)'s "allowable expenditure" = s38(1)(a)–(b) only — excludes (c) disposal costs.) The app must implement the s122(1) default and surface the s122(4)(b) option.
- The taxpayer may alternatively **prefer disposal treatment** for a small distribution (CG57838 — an informal preference, not a formal time-limited election; note the trade-off: disposal treatment consumes only a proportion of cost but **does** use annual exempt amount).

---

## 6. Capital losses

### 6.1 Ordering (A12 — GOV.UK)
1. **In-year allowable losses** are set against **in-year gains first**, *before* the annual exempt amount — even if this wastes part of the exemption.
2. If net gains still exceed the annual exempt amount, **brought-forward losses** may be used to reduce the net gain down to (but not below) the exempt amount.
3. Unused brought-forward losses carry forward indefinitely (until used or the taxpayer dies — **[VERIFY]** death treatment).
4. A loss must normally be **claimed within 4 years** of the end of the tax year of disposal (A12). The app must track unclaimed losses and warn as the deadline approaches.
5. Losses are computed by the identical matching engine (a disposal can produce a negative gain). "Allowable" losses exclude: losses on exempt assets, connected-person losses (only usable against gains on disposals to the same person **"at a time when they are connected persons"** — s18(3); **v1: flag**), and losses where a claim is out of time.

### 6.2 Loss register
Maintain per-owner: `losses_bf` (year, amount, claimed/unclaimed), `losses_in_year`, `losses_used`, `losses_carried_forward`, `losses_expired_unclaimed`.

---

## 7. Annual exempt amount

| Tax year | Annual exempt amount |
|---|---|
| 2023/24 | £6,000 |
| 2024/25 | £3,000 |
| 2025/26 | £3,000 |
| 2026/27 | £3,000 |

- All four years verified against the primary source: [GOV.UK "Capital Gains Tax rates and allowances"](https://www.gov.uk/guidance/capital-gains-tax-rates-and-allowances) (A13).
- The exemption is per individual per tax year, applied after in-year losses (§6.1), cannot create or increase a loss, and is **not** transferable between spouses.

---

## 8. CGT rates on shares (individuals)

### 8.1 Rate table

| Tax year | Disposal date | Lower rate (within unused basic-rate band) | Higher rate (above it) |
|---|---|---|---|
| 2023/24 | any | 10% | 20% |
| 2024/25 | 6 Apr – 29 Oct 2024 | 10% | 20% |
| 2024/25 | **30 Oct 2024** onwards | **18%** | **24%** |
| 2025/26 | any | 18% | 24% |
| 2026/27 | any | 18% | 24% |

- The 30 October 2024 rate change (Autumn Budget 2024): verified — GOV.UK rates page says 18%/24% applies to disposals **"on or after 30 October 2024"**; statutory anchor FA2025 s7(3) (A13).
- Rates above are for non-property gains (shares). Residential-property rates differ — out of scope.

### 8.2 Basic-rate band allocation (per tax year)
1. Start with the UK basic-rate band (£37,700; higher-rate threshold £50,270 with full personal allowance — A14; **the £50,270 threshold assumes the full personal allowance and tapers above £100,000 income**).
2. Taxable **income** (after personal allowance and income-tax deductions) consumes the band first. The app needs the user's taxable income as an input (manual entry, one number per year, or an income-module feed).
3. `remaining_band = max(0, 37,700 − taxable_income_after_PA)` — equivalently `max(0, 50,270 − total_income_before_PA)`. **Do not mix the two** (an earlier draft used `50,270 − taxable_income_after_PA`, which double-counts the allowance and overstates the band by £12,570). E.g. £20,000 after-PA income → remaining band £17,700. Matches GOV.UK's worked example at [gov.uk/capital-gains-tax/rates](https://www.gov.uk/capital-gains-tax/rates).
4. Taxable gains (after losses and annual exempt amount) fill `remaining_band` at the lower rate; the excess is taxed at the higher rate.

### 8.3 2024/25 split-year rate allocation — taxpayer-optimal, NOT chronological
- Gains must be split by disposal date: pre-30-Oct-2024 gains vs post-29-Oct-2024 gains, because the rate change is disposal-date-driven.
- **Ordering is taxpayer-optimal, not chronological:**
  - **Annual exempt amount:** one annual deduction, set against **highest-taxed gains first** (CG21500; CG18000: *"can be set off against gains in whatever way is most beneficial"*; GOV.UK: *"You can use your annual exempt amount against the gains charged at the highest rates"*).
  - **Losses:** TCGA s1F — *"Allowable losses to be used in most beneficial way"*.
  - **Basic-rate band:** TCGA s1I(7) as substituted by FA2025 — *"The individual may allocate so much of the unused part of the individual's basic rate band as then remains to gains…"* — the taxpayer's allocation choice; there is no "pre-change tranche consumes the band first" rule.
- The engine must implement optimal allocation. (Chronology happens to be optimal in Appendix C's old example but must not be hardcoded.) Narrow residual: no published HMRC step-by-step 2024/25 split prose — the interactive calculator's algorithm is unpublished (R5).

---

## 9. Income module (separate — never mixed into CGT)
- Cash dividends, scrip-dividend income values, interest, and (flagged) offshore-fund distributions feed an **income-tax schedule**: date, payer, gross amount, withholding tax, country.
- Withholding tax (e.g. 15% US under the UK–US treaty on Schwab dividends — **[VERIFY treaty rate and reclaim process]**) is an income-tax credit matter, not a CGT cost.
- Equalisation payments on fund purchases are **not** income (return of capital — reduce base cost or treat per fund reporting). **[NEEDS VERIFICATION for exact fund types.]**

---

## 10. Employee RSUs (e.g. Schwab stock-plan accounts)
- On **vesting**, the market value of the shares is employment income (commonly PAYE/NIC through payroll).
- CGT base cost on vest = amount charged as employment income (broadly market value at vest — HS287 (2025): *"If, because of your job, you acquire free or cheap shares or other securities outside an approved share scheme and not by exercising a share option, **the capital gains cost is generally their market value at the date you acquire them**"*) **+** any amount actually paid for the shares **+** qualifying acquisition costs.
- **Restricted shares are a SEPARATE CLASS** until the restrictions are removed — HS287 Q12: *"these shares are treated as a separate class of shares from any other shares in the company that you hold until the restrictions are removed"* — they must **not** be pooled or matched with ordinary holdings during the restriction. Model them as a distinct share-class bucket until the restriction-lift event, then merge.
- For **restricted securities** more generally, base cost = **actual cost plus amounts charged to Income Tax** on acquisition/variation/removal/disposal (HS287 §11.1 table) — not a single vest-date market value. This is where s431 elections bite; the app should prefer the employer's taxable value/payroll record where available and flag any RSU lot whose income value is estimated.
- **Options:** cost = option price + exercise price + s476 Income Tax amount; acquired at exercise (ERSM180040, ETASSUM48190).
- Unrestricted vested shares then behave as ordinary acquisitions in the matching engine (same-day/30-day/pool with all same-class shares in the same capacity).
- Shares sold immediately to cover withholding are **real disposals** — import them; do not net them off.

---

## 11. Transfers, wrappers and planning interactions

### 11.1 Inter-spouse transfers
No gain / no loss: the transferee inherits the transferor's **base cost**, but gets a **fresh acquisition date = the transfer date** — CG22200: *"The date of acquisition of the transferee is the date of disposal of the transferor."* The transferor's earlier acquisition dates play **no part** in the transferee's same-day/B&B matching. (An ECOVIS commentator piece claims full history inheritance — it contradicts HMRC's manual; the manual prevails.) v1: support as `TRANSFER_OUT`/`TRANSFER_IN` pair at cost, with the transferee's acquisition dated at transfer.

### 11.2 Bed-and-ISA
- Industry-wide position (ii.co.uk, J.P. Morgan, Fairstone — observed 10 Sep 2026): a GIA disposal followed by repurchase **inside an ISA** does **not** trigger the 30-day matching rule — the ISA acquisition is not identified with the GIA disposal (reported as a long-standing government/HMRC administrative position).
- **App behaviour:** ISA acquisitions never enter the taxable matching engine anyway (§0.2.2). The GIA disposal is therefore matched only against taxable acquisitions and the pool. **Flag:** this relies on the administrative position rather than explicit statute — cite the sources above and recommend accountant confirmation for large transactions.

### 11.3 Gifts and connected persons
Deemed disposal at market value; connected-person losses restricted (§6.1). **v1: flag for manual handling.**

---

## 12. Output: the Google Sheet evidence pack
The app must produce a workbook structured as **tax-accounting evidence** (cf. the user's reference sheet), with one row per disposal and full auditability:

**Sheet 1 — Disposal schedule (the core evidence):** for each disposal: date · security · quantity · gross proceeds (trade ccy + GBP) · FX rate & source · fees · Step-1 match (qty, cost) · Step-2 matches (each: acquisition date, qty, cost) · Step-3 pool match (qty, pool cost before/after, apportioned cost) · total allowable cost · gain/loss · pool state after.
**Sheet 2 — Acquisition & pool ledger:** every acquisition lot: date · qty · cost GBP · FX · consumed-by (disposal refs) · pooled qty/cost · pending vs pooled status.
**Sheet 3 — Corporate actions log:** every reorganisation/distribution with treatment applied and authority cited.
**Sheet 4 — Annual summary:** per tax year: total gains, in-year losses, net gains, AEA applied, brought-forward losses used, taxable gains, rate-band computation, tax due; loss carry-forward register; unclaimed-loss deadline warnings.
**Sheet 5 — Income schedule:** dividends/interest per §9.
**Sheet 6 — Flags & assumptions:** every **[NEEDS VERIFICATION]** / **[ASSUMPTION]** item the computation touched, in plain English, so an accountant can review exactly where judgement was applied.
**Sheet 7 — Inputs & parameters:** AEA table, rate tables, thresholds, FX sources — versioned per run.

---

## 13. Validation checklist (run before any release)
- [ ] Reproduce the HMRC toolkit **Ms Davy** example exactly (A9 §3 result: 16 Mar 2018 disposal matched to 7 Apr 2018 purchase, £60 gain; 10 Dec 2019 disposal from pool).
- [ ] Reproduce HS284's worked examples (A7).
- [ ] Same-day partial match: excess disposal → 30-day → pool; excess acquisition → pool.
- [ ] Overlapping 30-day windows: two disposals whose windows share an acquisition; earlier disposal consumes first.
- [ ] Acquisition fully consumed by B&B never appears in pool.
- [ ] Pool empties exactly to zero on full disposal (no rounding dust).
- [ ] 2024/25: disposals on 29 Oct vs 30 Oct taxed at different rates.
- [ ] Loss ordering: in-year loss wastes AEA before b/f losses touch the remainder.
- [ ] Small distribution ≤£3,000 reduces pool cost with no disposal and no AEA usage.
- [ ] Multi-broker: sale at broker A matched with purchase at broker B within 30 days.
- [ ] FX: gain computed from sterling legs; changing only the FX rate changes the gain.
- [ ] Every **[NEEDS VERIFICATION]** item in §14 is either resolved or surfaced on Sheet 6.

---

## 14. Uncertainty register (independent verification 10 Sep 2026 — resolved items updated; residuals must be flagged in-app, never silently resolved)

| # | Item | Status |
|---|---|---|
| U1 | Pool-entry timing for unmatched future acquisitions (§2.4) | **Outcome CONFIRMED** to statute (s106A(5) looks forward 30 days) + three HMRC sources (CG51560 Ex. 2, toolkit, HS284); the "pending buffer" mechanism is implementation choice, not HMRC wording. Downgraded from NEEDS VERIFICATION. |
| U2 | Same-day rule: individual-specific HMRC manual citation | **RESOLVED** — CG51560 (*"Share identification rules for capital gains tax from 6.4.2008: the 'same day' and 'bed and breakfast' identification rules"*) + CG51555 (four-step order). |
| U3 | HS284 "later acquisitions, earliest first" tail — statutory scope | Attributed by the manual to **s105(2)**, not s106A(6) (CG51555 step 4); reconcile against current statute text. Implement as exception in v1. |
| U4 | 2024/25 transitional ordering | **SUBSTANTIALLY RESOLVED** — taxpayer-optimal allocation: s1F (losses most beneficial), s1I(7) (taxpayer allocates basic-rate band), CG18000/CG21500 + GOV.UK (AEA against highest-rate gains first). Narrow residual: no published HMRC step-by-step 2024/25 split prose. |
| U5 | FX: accepted rate-source hierarchy; weekend/holiday treatment; broker actual-conversion rates | **STILL UNCERTAIN** — manuals say only "the spot rate applying at the date" (CG25391); no HMRC source names an accepted source or non-business-day convention. App must let the user pick/document the source and flag it on Sheet 6. |
| U6 | Rounding policy: per-computation vs return-level | **STILL UNCERTAIN** — no HMRC statement found; SA108 notes (2026) contain no rounding instruction. Interim: full precision internally; whole pence per disposal; whole pounds on the SA return. Flag as engineering choice. |
| U7 | Rights-issue sale/renunciation part-disposal apportionment | **RESOLVED** — market-value apportionment `pool_cost × proceeds / (proceeds + MV of retained shares)` (CG57857); apportion rateably across classes (CG57855). |
| U8 | Reorganisation boundary: rights exercised, nil-paid rights, fractional entitlements | NEEDS VERIFICATION (HS285/CG52000+) — flag. |
| U9 | Stock-dividend base cost: market-value substitution sub-point | Issuer-circular practice only; not in CG58750. Keep flagged. |
| U10 | s122(2) boundary: distribution exceeding pool cost | **CORRECTED** — s122(2) disapplied entirely → default s122(1) part-disposal; alternative s122(4)(b) shortcut (gain = distribution − expenditure, expenditure extinguished). s122(4) "allowable expenditure" = s38(1)(a)–(b) only. |
| U11 | Interest on borrowings | **RESOLVED** — excluded by **s38(3)** (not s39): *"Except as provided by section 40, no payment of interest shall be allowable under this section."* |
| U12 | Per-capacity segregation for s104 pools (joint accounts, trusts) | ASSUMPTION — CG51560 confirms per-capacity for same-day; s104 per-capacity pooling implied, not directly verified. Flag. |
| U13 | RSU restricted shares / s431 elections / options base cost | **CORRECTED** — restricted shares are a separate class until restrictions lift (HS287 Q12); restricted-securities base cost = actual cost + IT-charged amounts (HS287 §11.1); options per ERSM180040. |
| U14 | Spouse transfer: acquisition-date inheritance for matching | **CORRECTED** — transferee gets fresh acquisition date = transfer date (CG22200); transferor's dates play no part. |
| U15 | Bed-and-ISA non-matching | **NO HMRC SOURCE EXISTS** (searched CG manual, ISA guidance, HMRC forums, 10 Sep 2026) — industry commentary only. Flag to user/accountant, especially for large transactions. |
| U16 | Official GOV.UK citations for AEAs and rates | **RESOLVED** — [GOV.UK Capital Gains Tax rates and allowances](https://www.gov.uk/guidance/capital-gains-tax-rates-and-allowances) covers all years/periods; FA2025 s7(3) anchors 30-Oct-2024. |
| U17 | Loss carry-forward on death; unclaimed-loss mechanics beyond 4-year rule | NEEDS VERIFICATION (CG manual deceased-persons + s16/TMA70 s43). |
| U18 | Equalisation payments on fund purchases | NEEDS VERIFICATION — CG57705 is unit-trust-specific; OEIC application unconfirmed. Minor. |
| U19 | US withholding-tax treaty rate/credit mechanics (Schwab dividends) | NEEDS VERIFICATION — treaty text + HMRC DT manual. |
| U20 | s106A(3)/(4)/(5A) verbatim subsection text | Substance confirmed via HS284/CG51560; verbatim text not captured (legislation.gov.uk fetch failed in sandbox 10 Sep 2026). Re-verify with working browser before build. |
| U21 | DRIP treatment | No direct HMRC page found; "ordinary acquisition at price paid" follows by mechanism (distinction from CG58750). Low risk — keep flagged. |

---

## Appendix A — Worked example: basic B&B (HMRC toolkit pattern, A9)
- 15 Apr: buy 1,000 @ £1,300. 4 Aug: buy 1,000 @ £1,450. 19 Jan: buy 500 @ £950. → Pool: 2,500 shares, £3,700.
- 16 Mar (Yr2): sell 2,000 @ £6,850. 7 Apr (Yr2): buy 2,000 @ £6,790 (within 30 days).
- Step 1: no same-day acquisition. Step 2: entire 2,000 matched to 7 Apr purchase → gain = 6,850 − 6,790 = **£60**. The 7 Apr shares do not enter the pool.
- Later disposal of 2,200 shares: Step 1/2 find nothing → Step 3 from pool (2,500 shares/£3,700): allowable cost = 3,700 × 2,200/2,500 = £3,256.

## Appendix B — Worked example: overlapping 30-day windows
- D1 (1 May): dispose 100. D2 (20 May): dispose 100. Acquisition A: 25 May, 150 shares (within 30 days of **both** disposals).
- Process D1 first (s106A(4)): consumes 100 of A. D2's Step 2 then finds only 50 of A remaining → matches 50; the other 50 of D2 falls to Step 3 (pool). A never enters the pool (fully consumed).

## Appendix C — Worked example: 2024/25 rate boundary (taxpayer-optimal allocation)
- Taxable gains after losses/AEA: £20,000, all from shares; remaining basic-rate band £10,000; disposals: £12,000 gain on 15 Oct 2024 (10%/20% tranche), £8,000 gain on 5 Nov 2024 (18%/24% tranche).
- **Optimal allocation** (s1I(7), s1F, CG18000): the taxpayer allocates the £10,000 remaining band to whichever tranche minimises tax. Saving from band use: 10% tranche → saves 10% (20%−10%); 18% tranche → saves 6% (24%−18%). So allocate the full £10,000 band to the **15 Oct tranche**: £10,000 @ 10% + £2,000 @ 20%; 5 Nov tranche: £8,000 @ 24%. (Chronology happens to coincide here, but the engine must implement the taxpayer's allocation choice, not date order.)
- Note: in-year losses and the AEA are computed on the **whole-year** net gain; the AEA is set against the highest-taxed gains first (CG21500).

---

*End of specification v1.1 — independently verified against primary sources 10 Sep 2026 (see uk-cgt-verification-report.md). Next step: implementation of the calculation engine, then engine-level verification against the §13 checklist.*
