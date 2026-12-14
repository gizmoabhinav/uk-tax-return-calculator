"""Verified figures library — tax year 2026/27 (6 April 2026 – 5 April 2027).

Source: docs/uk-tax-figures-sheet-2026-27.md, v1.1, 6 Dec 2026.
Every figure here is VERIFIED against a primary GOV.UK / HMRC source named
in the sheet. Money is integer pence. Rates are Decimal fractions.

V1.1 items: Gift Aid band extension is implemented (ITA 2007 s414; HS342).
HICBC, 60-day CGT property reporting and chattels are verified in sheet
v1.1 but not yet computed by this engine.

The 2024/25 CGT rate split comes from the verified CGT spec v1.1 §8.1
(primary source GOV.UK "Capital Gains Tax rates and allowances", A13) and
is included only for the Appendix C validation case (T06c).
"""

from decimal import Decimal

TAX_YEAR = "2026-27"

# --- Income tax: England, Wales and Northern Ireland (figures sheet §1) ---
PERSONAL_ALLOWANCE_PENCE = 1_257_000            # £12,570
PA_INCOME_LIMIT_PENCE = 10_000_000              # £100,000
PA_TAPER_NUMERATOR = Decimal(1)                 # -£1 per £2 over the limit
PA_TAPER_DENOMINATOR = Decimal(2)
BASIC_RATE_BAND_PENCE = 3_770_000               # £37,700 of taxable income
HIGHER_THRESHOLD_TOTAL_PENCE = 12_514_000        # £125,140 total income
RATE_BASIC = Decimal("0.20")
RATE_HIGHER = Decimal("0.40")
RATE_ADDITIONAL = Decimal("0.45")
# Gift Aid (sheet §1, HS342): net donations gross up x100/80; basic and
# higher bands extend by the gross amount; gross also reduces ANI.
GIFT_AID_GROSS_NUMERATOR = Decimal(100)
GIFT_AID_GROSS_DENOMINATOR = Decimal(80)

# --- Savings income (figures sheet §3) ---
STARTING_RATE_MAX_PENCE = 500_000               # £5,000 at 0%
STARTING_RATE_NIL_AT_PENCE = 1_757_000           # £17,570 non-savings income
PSA_BASIC_PENCE = 100_000                        # £1,000
PSA_HIGHER_PENCE = 50_000                        # £500
PSA_ADDITIONAL_PENCE = 0
SAVINGS_RATES = (RATE_BASIC, RATE_HIGHER, RATE_ADDITIONAL)

# --- Dividends (figures sheet §4) ---
DIVIDEND_ALLOWANCE_PENCE = 50_000                # £500, 0% rate band
DIVIDEND_RATE_BASIC = Decimal("0.1075")          # 10.75%
DIVIDEND_RATE_HIGHER = Decimal("0.3575")         # 35.75%
DIVIDEND_RATE_ADDITIONAL = Decimal("0.3935")     # 39.35%
DIVIDEND_RATES = (DIVIDEND_RATE_BASIC, DIVIDEND_RATE_HIGHER,
                  DIVIDEND_RATE_ADDITIONAL)

# --- Capital gains (figures sheet §5) ---
AEA_INDIVIDUAL_PENCE = 300_000                   # £3,000
CGT_RATE_LOW = Decimal("0.18")                    # 18% within basic band
CGT_RATE_HIGH = Decimal("0.24")                   # 24% above it
# 2024/25 split (spec §8.1, A13) — Appendix C case only.
CGT_2024_25_PRE_30_OCT = (Decimal("0.10"), Decimal("0.20"))
CGT_2024_25_POST_29_OCT = (Decimal("0.18"), Decimal("0.24"))

# --- Pensions (figures sheet §6) ---
ANNUAL_ALLOWANCE_PENCE = 6_000_000               # £60,000
TAPER_THRESHOLD_INCOME_PENCE = 20_000_000        # £200,000
TAPER_ADJUSTED_INCOME_PENCE = 26_000_000         # £260,000
MIN_TAPERED_AA_PENCE = 1_000_000                 # £10,000
MPAA_PENCE = 1_000_000                            # £10,000
LUMP_SUM_ALLOWANCE_PENCE = 26_827_500             # £268,275


def figures_json():
    """Compact JSON-able library, for the connector's get_figures operation."""
    return {
        "tax_year": TAX_YEAR,
        "personal_allowance_pence": PERSONAL_ALLOWANCE_PENCE,
        "pa_income_limit_pence": PA_INCOME_LIMIT_PENCE,
        "basic_rate_band_pence": BASIC_RATE_BAND_PENCE,
        "higher_threshold_total_pence": HIGHER_THRESHOLD_TOTAL_PENCE,
        "rates": {"basic": "0.20", "higher": "0.40", "additional": "0.45"},
        "starting_rate_max_pence": STARTING_RATE_MAX_PENCE,
        "starting_rate_nil_at_pence": STARTING_RATE_NIL_AT_PENCE,
        "psa_pence": {"basic": PSA_BASIC_PENCE, "higher": PSA_HIGHER_PENCE,
                      "additional": PSA_ADDITIONAL_PENCE},
        "dividend_allowance_pence": DIVIDEND_ALLOWANCE_PENCE,
        "dividend_rates": {"basic": "0.1075", "higher": "0.3575",
                           "additional": "0.3935"},
        "aea_individual_pence": AEA_INDIVIDUAL_PENCE,
        "cgt_rates": {"low": "0.18", "high": "0.24"},
        "annual_allowance_pence": ANNUAL_ALLOWANCE_PENCE,
        "taper_threshold_income_pence": TAPER_THRESHOLD_INCOME_PENCE,
        "taper_adjusted_income_pence": TAPER_ADJUSTED_INCOME_PENCE,
        "min_tapered_aa_pence": MIN_TAPERED_AA_PENCE,
        "mpaa_pence": MPAA_PENCE,
        "lump_sum_allowance_pence": LUMP_SUM_ALLOWANCE_PENCE,
        "gift_aid_gross_up": "100/80",
        "source": "docs/uk-tax-figures-sheet-2026-27.md v1.1 (VERIFIED figures only)",
    }
