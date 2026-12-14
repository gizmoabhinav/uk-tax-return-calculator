"""Income tax calculation core — 2026/27, England / Wales / Northern Ireland.

Figures: docs/uk-tax-figures-sheet-2026-27.md (VERIFIED only).
Stacking order (figures sheet §7; ITA 2007 s16): non-savings income,
then savings, then dividends, then CGT — each taxed at the rates for the
band it falls in.

Nil-rate bands are slices, not deductions: income covered by the Personal
Allowance, the savings starting rate, the Personal Savings Allowance and
the dividend allowance still counts as taxable income and still uses up
the basic-rate band (LITRG on the PSA; ITA 2007 s12B). The test suite's
T11 applied the PSA as a deduction before stacking — that is wrong, and
the engine does not follow it (see TEST-REPORT.md).

Rounding: each rate-slice is rounded to whole pence, half up, then summed
(the test suite's T05 implies per-slice rounding: £512.775 + £1,690.975
= £512.78 + £1,690.98).

Gift Aid is implemented (sheet v1.1 §1; ITA 2007 s414; HS342).
Out of scope: HICBC, student loans, payments on account.
Scotland rates are not implemented (figures sheet §2 is context only).
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext

from figures_2026_27 import (
    PERSONAL_ALLOWANCE_PENCE, PA_INCOME_LIMIT_PENCE,
    BASIC_RATE_BAND_PENCE, HIGHER_THRESHOLD_TOTAL_PENCE,
    RATE_BASIC, RATE_HIGHER, RATE_ADDITIONAL,
    STARTING_RATE_MAX_PENCE, STARTING_RATE_NIL_AT_PENCE,
    PSA_BASIC_PENCE, PSA_HIGHER_PENCE, PSA_ADDITIONAL_PENCE,
    DIVIDEND_ALLOWANCE_PENCE, DIVIDEND_RATES,
    AEA_INDIVIDUAL_PENCE, CGT_RATE_LOW, CGT_RATE_HIGH,
    ANNUAL_ALLOWANCE_PENCE, TAPER_THRESHOLD_INCOME_PENCE,
    TAPER_ADJUSTED_INCOME_PENCE, MIN_TAPERED_AA_PENCE, MPAA_PENCE,
    LUMP_SUM_ALLOWANCE_PENCE,
    GIFT_AID_GROSS_NUMERATOR, GIFT_AID_GROSS_DENOMINATOR,
)

getcontext().prec = 28
PENCE = Decimal("1")
ZERO = Decimal(0)


class EngineError(Exception):
    """Raised when the engine cannot compute — never silently resolved."""


def _dec(value):
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def _round_pence(value):
    return int(_dec(value).quantize(PENCE, rounding=ROUND_HALF_UP))


def personal_allowance(adjusted_net_income_pence):
    """PA £12,570, tapered £1 per £2 over £100,000, floor £0 (sheet §1)."""
    ani = _dec(adjusted_net_income_pence)
    excess = max(ZERO, ani - _dec(PA_INCOME_LIMIT_PENCE))
    reduction = (excess / Decimal(2)).quantize(PENCE, rounding=ROUND_HALF_UP)
    return max(0, PERSONAL_ALLOWANCE_PENCE - int(reduction))


def marginal_rate(total_income_pence):
    """Top Income Tax rate on total income (for pension charges)."""
    total = _dec(total_income_pence)
    if total > _dec(HIGHER_THRESHOLD_TOTAL_PENCE):
        return RATE_ADDITIONAL
    if total > _dec(5_027_000):  # £50,270 higher-rate threshold, full PA
        return RATE_HIGHER
    return RATE_BASIC


def _tax_slices(amount_pence, band_used_pence, pa_pence, rates,
                band_extension_pence=0):
    """Tax one slice of income by walking the bands from band_used.

    rates: (basic, higher, additional) as Decimals.
    Returns (tax_pence int, band_used_after int). Each rate-slice is
    rounded to whole pence, half up.
    """
    amount = _dec(amount_pence)
    used = _dec(band_used_pence)
    pa = _dec(pa_pence)
    tax = 0
    basic_band = _dec(BASIC_RATE_BAND_PENCE) + _dec(band_extension_pence)
    basic_cap = max(ZERO, basic_band - used)
    higher_cap = max(
        ZERO,
        (_dec(HIGHER_THRESHOLD_TOTAL_PENCE) - pa
         + _dec(band_extension_pence)) - max(used, basic_band),
    )
    for cap, rate in ((basic_cap, rates[0]), (higher_cap, rates[1]),
                      (None, rates[2])):
        if amount <= 0:
            break
        take = amount if cap is None else min(amount, cap)
        if take > 0:
            tax += _round_pence(take * rate)
            amount -= take
            used += take
    return tax, int(used)


def compute_income_tax(inputs):
    """Compute Income Tax + CGT for one person, one tax year (2026/27).

    inputs (pence, int):
      non_savings_pence, savings_pence, dividends_pence,
      gains_pence (default 0), losses_in_year_pence (default 0),
      losses_brought_forward_pence (default 0),
      gift_aid_donations_net_pence (default 0),
      adjusted_net_income_pence (optional; defaults to total income
        less grossed-up Gift Aid),
      tax_free_lump_sum_pence (optional; must be within the allowance).
    Returns a breakdown dict, all money in integer pence.
    """
    non_sav = int(inputs.get("non_savings_pence", 0))
    savings = int(inputs.get("savings_pence", 0))
    dividends = int(inputs.get("dividends_pence", 0))
    gains = int(inputs.get("gains_pence", 0))
    losses_iy = int(inputs.get("losses_in_year_pence", 0))
    losses_bf = int(inputs.get("losses_brought_forward_pence", 0))
    gift_aid_net = int(inputs.get("gift_aid_donations_net_pence", 0))
    for name, value in (("non_savings", non_sav), ("savings", savings),
                        ("dividends", dividends), ("gains", gains),
                        ("losses_in_year", losses_iy),
                        ("losses_brought_forward", losses_bf),
                        ("gift_aid_donations_net", gift_aid_net)):
        if value < 0:
            raise EngineError("%s must not be negative: %s" % (name, value))

    lump = int(inputs.get("tax_free_lump_sum_pence", 0))
    if lump > LUMP_SUM_ALLOWANCE_PENCE:
        raise EngineError(
            "tax-free lump sum %d exceeds the £268,275 allowance — excess "
            "treatment is out of scope for the skeleton" % lump)

    gift_aid_gross = _round_pence(
        _dec(gift_aid_net) * GIFT_AID_GROSS_NUMERATOR
        / GIFT_AID_GROSS_DENOMINATOR)
    total_income = non_sav + savings + dividends
    ani = int(inputs.get("adjusted_net_income_pence",
                         max(0, total_income - gift_aid_gross)))
    pa = personal_allowance(ani)

    # --- Non-savings income: PA first, then 20/40/45 ---
    unused_pa = max(0, pa - non_sav)
    taxable_non_sav = max(0, non_sav - pa)
    income_tax, band_used = _tax_slices(
        taxable_non_sav, 0, pa, (RATE_BASIC, RATE_HIGHER, RATE_ADDITIONAL),
        gift_aid_gross)

    # --- Savings: unused PA, then starting rate, then PSA, then rates ---
    savings_after_pa = max(0, savings - unused_pa)
    sr_band = max(0, STARTING_RATE_MAX_PENCE
                  - max(0, non_sav - pa))
    sr_amount = min(savings_after_pa, sr_band)  # 0% slice, occupies band
    after_sr = savings_after_pa - sr_amount

    # PSA size: determined by total taxable income, ignoring the PSA and
    # dividend allowance themselves (ITA 2007 s12B).
    band_test = taxable_non_sav + savings_after_pa + dividends
    if band_test > HIGHER_THRESHOLD_TOTAL_PENCE - pa + gift_aid_gross:
        psa_amount = PSA_ADDITIONAL_PENCE
    elif band_test > BASIC_RATE_BAND_PENCE + gift_aid_gross:
        psa_amount = PSA_HIGHER_PENCE
    else:
        psa_amount = PSA_BASIC_PENCE
    psa_used = min(after_sr, psa_amount)  # 0% slice, occupies band
    taxable_savings = after_sr - psa_used
    savings_tax, _ = _tax_slices(
        taxable_savings,
        taxable_non_sav + sr_amount + psa_used, pa,
        (RATE_BASIC, RATE_HIGHER, RATE_ADDITIONAL), gift_aid_gross)

    # --- Dividends: £500 allowance at 0% (occupies band), then rates ---
    div_band_used = taxable_non_sav + savings_after_pa
    allowance_used = min(dividends, DIVIDEND_ALLOWANCE_PENCE)
    taxable_divs = dividends - allowance_used
    dividend_tax, _ = _tax_slices(
        taxable_divs, div_band_used + allowance_used, pa, DIVIDEND_RATES,
        gift_aid_gross)

    # --- CGT: in-year losses, then b/f losses (down to the AEA), then AEA ---
    net_gains = gains - losses_iy
    bf_used = 0
    taxable_gains = 0
    if net_gains > 0:
        bf_used = min(losses_bf, max(0, net_gains - AEA_INDIVIDUAL_PENCE))
        taxable_gains = max(0, net_gains - bf_used - AEA_INDIVIDUAL_PENCE)
    # Total taxable income (nil-rate slices still count) consumes the band.
    total_taxable = taxable_non_sav + savings_after_pa + dividends
    remaining_band = max(
        0, BASIC_RATE_BAND_PENCE + gift_aid_gross - total_taxable)
    cgt_tax = 0
    if taxable_gains > 0:
        low_part = min(taxable_gains, remaining_band)
        high_part = taxable_gains - low_part
        cgt_tax = (_round_pence(_dec(low_part) * CGT_RATE_LOW)
                   + _round_pence(_dec(high_part) * CGT_RATE_HIGH))

    total_tax = income_tax + savings_tax + dividend_tax + cgt_tax
    return {
        "personal_allowance_pence": pa,
        "gift_aid_gross_pence": gift_aid_gross,
        "basic_rate_band_pence": BASIC_RATE_BAND_PENCE + gift_aid_gross,
        "taxable_non_savings_pence": taxable_non_sav,
        "income_tax_pence": income_tax,
        "savings_tax_pence": savings_tax,
        "dividend_tax_pence": dividend_tax,
        "taxable_gains_pence": taxable_gains,
        "brought_forward_losses_used_pence": bf_used,
        "cgt_tax_pence": cgt_tax,
        "total_tax_pence": total_tax,
    }


def cgt_tax_on_tranches(tranches, remaining_band_pence):
    """CGT on gains split by rate period (spec §8.3, Appendix C).

    tranches: [{"gain_pence", "low_rate", "high_rate"}].
    The taxpayer allocates the remaining basic-rate band to whichever
    tranche minimises tax — the biggest (high − low) saving first
    (TCGA s1I(7), s1F; CG18000/CG21500). Returns tax in pence.
    """
    remaining = int(remaining_band_pence)
    tax = 0
    ordered = sorted(
        tranches,
        key=lambda t: _dec(t["high_rate"]) - _dec(t["low_rate"]),
        reverse=True)
    for tranche in ordered:
        gain = int(tranche["gain_pence"])
        low = _dec(tranche["low_rate"])
        high = _dec(tranche["high_rate"])
        at_low = min(gain, remaining)
        at_high = gain - at_low
        tax += _round_pence(_dec(at_low) * low)
        tax += _round_pence(_dec(at_high) * high)
        remaining -= at_low
    return tax


def annual_allowance_charge(adjusted_income_pence, threshold_income_pence,
                            contributions_pence):
    """Tapered annual allowance charge (figures sheet §6).

    Taper applies only when threshold income > £200,000 AND adjusted
    income > £260,000. Reduction £1 per £2 over £260,000, minimum AA
    £10,000. Excess charged at the marginal rate.
    """
    adjusted = int(adjusted_income_pence)
    threshold = int(threshold_income_pence)
    contributions = int(contributions_pence)
    if threshold > TAPER_THRESHOLD_INCOME_PENCE \
            and adjusted > TAPER_ADJUSTED_INCOME_PENCE:
        reduction = (adjusted - TAPER_ADJUSTED_INCOME_PENCE) // 2
        tapered = max(MIN_TAPERED_AA_PENCE,
                      ANNUAL_ALLOWANCE_PENCE - reduction)
    else:
        tapered = ANNUAL_ALLOWANCE_PENCE
    excess = max(0, contributions - tapered)
    charge = _round_pence(_dec(excess) * marginal_rate(adjusted))
    return {"tapered_aa_pence": tapered, "excess_pence": excess,
            "charge_pence": charge}


def mpaa_charge(total_income_pence, contributions_pence, flexibly_accessed):
    """Money purchase annual allowance charge (figures sheet §6)."""
    if not flexibly_accessed:
        return {"mpaa_pence": MPAA_PENCE, "excess_pence": 0, "charge_pence": 0}
    contributions = int(contributions_pence)
    excess = max(0, contributions - MPAA_PENCE)
    charge = _round_pence(
        _dec(excess) * marginal_rate(int(total_income_pence)))
    return {"mpaa_pence": MPAA_PENCE, "excess_pence": excess,
            "charge_pence": charge}
