"""Local CLI — the JSON interface the connector will wrap (Sprint 3).

Usage:
  python3 cli.py <case.json>        compute the case, print JSON
  python3 cli.py --figures          print the verified figures library
  python3 cli.py --validate <case>  schema-check the case, print the verdict

Design (connector design doc): structured input in, structured figures
out; figures only, no prose. Unknown events are a hard stop with a named
error, never silently resolved. Exit code 0 on success, 2 on a validation
or computation error (message on stderr).
"""

import argparse
import json
import sys
from datetime import date

sys.path.insert(0, __file__.rsplit("/", 1)[0])

from cgt_matching import run_matching, EngineError as MatchingError
from figures_2026_27 import figures_json
from income_tax import (compute_income_tax, cgt_tax_on_tranches,
                        annual_allowance_charge, mpaa_charge,
                        EngineError as TaxError)

KNOWN_KINDS = ("cgt_matching", "income", "cgt_tax", "pension_aa",
               "pension_mpaa")


def _require(case, *fields):
    for field in fields:
        if field not in case:
            raise ValueError("missing field: %s" % field)


def _check_pence(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError("%s must be a non-negative integer (pence): %r"
                         % (name, value))


def _check_decimal(value, name, minimum):
    """Quantities and per-share prices may be fractional pence (spec §0.3:
    keep ≥6dp internally). Accepts int/float/str, converts exactly."""
    from decimal import Decimal, InvalidOperation
    if isinstance(value, bool):
        raise ValueError("%s must be a number: %r" % (name, value))
    try:
        dec = Decimal(str(value))
    except InvalidOperation:
        raise ValueError("%s must be a number: %r" % (name, value))
    if dec < Decimal(str(minimum)):
        raise ValueError("%s must be >= %s: %r" % (name, minimum, value))


def validate_case(case):
    """Schema-check a case. Returns a list of problems (empty = valid)."""
    problems = []
    kind = case.get("kind")
    if kind not in KNOWN_KINDS:
        return ["unknown kind %r (known: %s)" % (kind, ", ".join(KNOWN_KINDS))]
    inputs = case.get("inputs")
    if not isinstance(inputs, dict):
        return ["missing or invalid 'inputs' object"]
    try:
        if kind == "cgt_matching":
            _require(inputs, "events")
            for i, ev in enumerate(inputs["events"]):
                if ev.get("type") not in ("BUY", "SELL"):
                    problems.append(
                        "event %d: unknown type %r" % (i, ev.get("type")))
                date.fromisoformat(str(ev.get("date")))
                _check_decimal(ev.get("qty"), "event %d qty" % i, 0)
                _check_decimal(ev.get("price_pence"),
                               "event %d price_pence" % i, 0)
            pool = inputs.get("opening_pool") or {}
            _check_decimal(pool.get("qty", 0), "opening_pool.qty", 0)
            _check_decimal(pool.get("cost_pence", 0),
                           "opening_pool.cost_pence", 0)
        elif kind == "income":
            for name in ("non_savings_pence", "savings_pence",
                         "dividends_pence", "gains_pence",
                         "losses_in_year_pence", "losses_brought_forward_pence",
                         "adjusted_net_income_pence",
                         "tax_free_lump_sum_pence",
                         "gift_aid_donations_net_pence"):
                if name in inputs:
                    _check_pence(inputs[name], name)
        elif kind == "cgt_tax":
            _require(inputs, "tranches", "remaining_band_pence")
            _check_pence(inputs["remaining_band_pence"], "remaining_band_pence")
            for i, tranche in enumerate(inputs["tranches"]):
                _check_pence(tranche.get("gain_pence"),
                             "tranche %d gain_pence" % i)
                for rate in ("low_rate", "high_rate"):
                    float(tranche[rate])
        elif kind == "pension_aa":
            for name in ("adjusted_income_pence", "threshold_income_pence",
                         "contributions_pence"):
                _require(inputs, name)
                _check_pence(inputs[name], name)
        elif kind == "pension_mpaa":
            for name in ("total_income_pence", "contributions_pence"):
                _require(inputs, name)
                _check_pence(inputs[name], name)
    except (ValueError, TypeError, KeyError) as exc:
        problems.append(str(exc))
    return problems


def compute_case(case):
    """Run one case through the engine. Returns the computed result dict."""
    problems = validate_case(case)
    if problems:
        raise ValueError("invalid case: " + "; ".join(problems))
    kind = case["kind"]
    inputs = case["inputs"]
    if kind == "cgt_matching":
        return run_matching(inputs["events"], inputs.get("opening_pool"))
    if kind == "income":
        return compute_income_tax(inputs)
    if kind == "cgt_tax":
        return {"tax_pence": cgt_tax_on_tranches(
            inputs["tranches"], inputs["remaining_band_pence"])}
    if kind == "pension_aa":
        return annual_allowance_charge(
            inputs["adjusted_income_pence"], inputs["threshold_income_pence"],
            inputs["contributions_pence"])
    if kind == "pension_mpaa":
        return mpaa_charge(inputs["total_income_pence"],
                           inputs["contributions_pence"],
                           inputs.get("flexibly_accessed", False))
    raise ValueError("unknown kind %r" % kind)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", help="test-case JSON file")
    parser.add_argument("--figures", action="store_true",
                        help="print the verified figures library")
    parser.add_argument("--validate", action="store_true",
                        help="schema-check the case instead of computing it")
    args = parser.parse_args(argv)

    try:
        if args.figures:
            print(json.dumps(figures_json(), indent=2))
            return 0
        if not args.case:
            parser.error("a case file is required (or --figures)")
        with open(args.case) as handle:
            case = json.load(handle)
        if args.validate:
            problems = validate_case(case)
            print(json.dumps({"case": case.get("case"),
                              "valid": not problems,
                              "problems": problems}, indent=2))
            return 0 if not problems else 2
        print(json.dumps(compute_case(case), indent=2))
        return 0
    except (ValueError, MatchingError, TaxError, KeyError,
            FileNotFoundError, json.JSONDecodeError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
