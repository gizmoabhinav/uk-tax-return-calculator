# Engine skeleton — UK tax return calculator

**Status: Sprint 2, 14 Dec 2026.** The deterministic core: the code
that computes. Python 3, standard library only, `Decimal` arithmetic in
pence — never floats.

## Runtime choice

Python (stdlib only). The connector design left the runtime open (Node vs
Python); Python was chosen because the sandbox runs it deterministically,
`Decimal` gives exact pence arithmetic with no float drift, and there are
no dependencies to install or audit. The JSON interface (`cli.py`) is the
fixed contract — the runtime can change without the interface changing.

## Layout

| File | Concern |
| --- | --- |
| `figures_2026_27.py` | The verified figures library (2026/27 only). |
| `cgt_matching.py` | Share identification: same-day → 30-day → Section 104 pool. |
| `income_tax.py` | Income tax core: PA + taper, stacking, savings, dividends, CGT tax, pension charges. |
| `cli.py` | JSON interface: `compute`, `--validate`, `--figures`. |
| `run_tests.py` | Test harness — runs every case through the CLI, writes `TEST-REPORT.md`. |
| `cases/` | Test-case JSON (canary + T01–T14, with T06 split into a/b/c). |

## How to run the tests

```sh
cd engine
python3 run_tests.py        # exit 0 when every runnable case passes
```

The harness runs each case through `cli.py` (the real JSON interface, not
an import shortcut) and compares only the fields the case's expected block
names. Current result: **16 PASS, 0 FAIL, 1 NOT RUN** — the NOT RUN is
T12 payments on account, whose basis is not yet verified, not a failure.
T10 Gift Aid now runs (figures library v1.1, 14 Dec 2026). The first run caught two errors in the test suite's
own hand-worked numbers (T07, T11) — both were corrected in the suite,
not the engine (see `TEST-REPORT.md`).

Single case, by hand:

```sh
python3 cli.py cases/canary.json     # computed result as JSON
python3 cli.py --validate cases/T01.json
python3 cli.py --figures             # the verified figures library
```

## What the engine implements

- **CGT matching** (spec §2.1–§2.3): same-day aggregation, 30-day
  bed-and-breakfast with earliest-first ordering and no double-use, the
  §2.1 held-back excess rule (same-day excess is claimable by *earlier*
  disposals' Step 2, never by its own disposal's Step 2), Section 104
  pooling with quantity apportionment, pool-entry timing (§2.4 — an
  acquisition pools only once no disposal can still claim it).
- **Income tax** (figures sheet): Personal Allowance with taper,
  stacking non-savings → savings → dividends → CGT, savings starting
  rate, Personal Savings Allowance, dividend allowance, CGT annual exempt
  amount with in-year-then-brought-forward loss ordering, 18%/24% CGT
  rates, taxpayer-optimal 2024/25 tranche allocation (spec §8.3), pension
  annual-allowance taper and MPAA charges.
- **Hard stops**: unknown event types, disposals exceeding the pool (the
  §2.5 later-acquisitions tail / short positions), lump sums over the
  allowance, negative amounts — all raise a named error, never a guess.

## What is NOT implemented yet

- **Later-module scenarios T15–T27** (student loans, HICBC, property CGT,
  crypto, rental, self-employment, partnership, foreign, trusts,
  residence/split year, non-resident, penalties, deceased estates) —
  shaped in the test suite with no worked numbers.
- **Three of the 4 v1.1 figures-sheet items** (HICBC, 60-day CGT property
  reporting, chattels) — verified in sheet v1.1 but not yet computed.
  Gift Aid is implemented (gross-up ×100/80, band extension, ANI
  reduction; T10 passes at £11,182.00). T12 awaits a verified
  payments-on-account basis.
- **Scotland rates** (figures sheet §2 is context only), corporate
  actions (splits, rights, distributions), FX conversion, multi-bucket
  events, loss carry-forward register, `filing_pack` output.
- The connector itself (Sprint 3) — `cli.py` is the interface it wraps.
