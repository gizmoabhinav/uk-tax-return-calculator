"use strict";
/* UK tax calculator 2026/27 — browser port of engine/income_tax.py.
   Integer pence only; rates are exact rationals; each rate slice is
   rounded half-up to whole pence, then summed (same rule as the engine).
   Figures: docs/uk-tax-figures-sheet-2026-27.md v1.1 (VERIFIED only).
   Scope: England/Wales/NI employment, savings, dividends, CGT gains,
   Gift Aid. Out of scope flags are surfaced, never silently computed. */
const F = {
  PA: 1257000, PA_LIMIT: 10000000, BASIC_BAND: 3770000,
  HIGHER_TOTAL: 12514000, SR_MAX: 500000,
  PSA: [100000, 50000, 0], DIV_ALLOW: 50000, AEA: 300000,
};
const RATES = [[20,100],[40,100],[45,100]];
const DIV_RATES = [[1075,10000],[3575,10000],[3935,10000]];
const CGT = [[18,100],[24,100]];
function roundDiv(n, d) { return Math.floor((n + d / 2) / d); } // d even, n>=0
function taxSlices(amount, used, pa, rates, ext) {
  let tax = 0, left = amount;
  const basicBand = F.BASIC_BAND + ext;
  const basicCap = Math.max(0, basicBand - used);
  const higherCap = Math.max(0, (F.HIGHER_TOTAL - pa + ext) - Math.max(used, basicBand));
  const caps = [basicCap, higherCap, Infinity];
  for (let i = 0; i < 3 && left > 0; i++) {
    const take = Math.min(left, caps[i]);
    if (take > 0) { tax += roundDiv(take * rates[i][0], rates[i][1]); left -= take; used += take; }
  }
  return tax;
}
function computeTax(inp) {
  const g = k => { const v = inp[k] || 0; if (!Number.isInteger(v) || v < 0) throw new Error(k + " must be a non-negative integer (pence)"); return v; };
  const nonSav = g("non_savings_pence"), savings = g("savings_pence"),
    dividends = g("dividends_pence"), gains = g("gains_pence"),
    lossesIy = g("losses_in_year_pence"), lossesBf = g("losses_brought_forward_pence"),
    giftNet = g("gift_aid_donations_net_pence");
  const giftGross = roundDiv(giftNet * 100, 80);
  const totalIncome = nonSav + savings + dividends;
  const ani = inp.adjusted_net_income_pence != null ? g("adjusted_net_income_pence")
    : Math.max(0, totalIncome - giftGross);
  const pa = Math.max(0, F.PA - roundDiv(Math.max(0, ani - F.PA_LIMIT), 2));
  const unusedPa = Math.max(0, pa - nonSav);
  const taxableNonSav = Math.max(0, nonSav - pa);
  const incomeTax = taxSlices(taxableNonSav, 0, pa, RATES, giftGross);
  const savingsAfterPa = Math.max(0, savings - unusedPa);
  const srBand = Math.max(0, F.SR_MAX - Math.max(0, nonSav - pa));
  const srAmount = Math.min(savingsAfterPa, srBand);
  const afterSr = savingsAfterPa - srAmount;
  const bandTest = taxableNonSav + savingsAfterPa + dividends;
  const psa = bandTest > F.HIGHER_TOTAL - pa + giftGross ? F.PSA[2]
    : bandTest > F.BASIC_BAND + giftGross ? F.PSA[1] : F.PSA[0];
  const psaUsed = Math.min(afterSr, psa);
  const savingsTax = taxSlices(afterSr - psaUsed,
    taxableNonSav + srAmount + psaUsed, pa, RATES, giftGross);
  const divAllowUsed = Math.min(dividends, F.DIV_ALLOW);
  const dividendTax = taxSlices(dividends - divAllowUsed,
    taxableNonSav + savingsAfterPa + divAllowUsed, pa, DIV_RATES, giftGross);
  const netGains = gains - lossesIy;
  let bfUsed = 0, taxableGains = 0;
  if (netGains > 0) {
    bfUsed = Math.min(lossesBf, Math.max(0, netGains - F.AEA));
    taxableGains = Math.max(0, netGains - bfUsed - F.AEA);
  }
  const remainingBand = Math.max(0, F.BASIC_BAND + giftGross -
    (taxableNonSav + savingsAfterPa + dividends));
  let cgtTax = 0;
  if (taxableGains > 0) {
    const low = Math.min(taxableGains, remainingBand);
    cgtTax = roundDiv(low * CGT[0][0], CGT[0][1]) +
             roundDiv((taxableGains - low) * CGT[1][0], CGT[1][1]);
  }
  return {
    personal_allowance_pence: pa, gift_aid_gross_pence: giftGross,
    basic_rate_band_pence: F.BASIC_BAND + giftGross,
    taxable_non_savings_pence: taxableNonSav, income_tax_pence: incomeTax,
    savings_tax_pence: savingsTax, dividend_tax_pence: dividendTax,
    taxable_gains_pence: taxableGains,
    brought_forward_losses_used_pence: bfUsed, cgt_tax_pence: cgtTax,
    total_tax_pence: incomeTax + savingsTax + dividendTax + cgtTax,
  };
}
if (typeof module !== "undefined") module.exports = { computeTax };
if (typeof document !== "undefined") {
  const $ = id => document.getElementById(id);
  const pounds = p => "£" + (p / 100).toLocaleString("en-GB",
    { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const readPence = id => Math.round((parseFloat($(id).value) || 0) * 100);
  function run() {
    const flags = [];
    document.querySelectorAll("[data-flag]:checked").forEach(el =>
      flags.push(el.dataset.flag));
    try {
      const r = computeTax({
        non_savings_pence: readPence("nonSav"), savings_pence: readPence("savings"),
        dividends_pence: readPence("dividends"), gains_pence: readPence("gains"),
        losses_in_year_pence: readPence("lossesIy"),
        losses_brought_forward_pence: readPence("lossesBf"),
        gift_aid_donations_net_pence: readPence("giftAid"),
      });
      $("total").textContent = pounds(r.total_tax_pence);
      const rows = [
        ["Personal Allowance", r.personal_allowance_pence],
        ["Gift Aid grossed up (band extension)", r.gift_aid_gross_pence],
        ["Basic-rate band", r.basic_rate_band_pence],
        ["Taxable non-savings income", r.taxable_non_savings_pence],
        ["Income tax", r.income_tax_pence], ["Savings tax", r.savings_tax_pence],
        ["Dividend tax", r.dividend_tax_pence],
        ["Taxable gains after losses + £3,000 AEA", r.taxable_gains_pence],
        ["Capital Gains Tax", r.cgt_tax_pence], ["Total tax due", r.total_tax_pence],
      ];
      $("evidence").innerHTML = rows.map(([k, v]) =>
        `<tr><td>${k}</td><td class="n">${pounds(v)}</td></tr>`).join("");
      $("flags").innerHTML = flags.length
        ? "<strong>Not computed — needs a later module:</strong><ul>" +
          flags.map(f => `<li>${f}</li>`).join("") + "</ul>"
        : "No out-of-scope items flagged.";
      $("error").textContent = "";
    } catch (e) { $("error").textContent = e.message; }
  }
  document.querySelectorAll("input").forEach(el => el.addEventListener("input", run));
  run();
}
