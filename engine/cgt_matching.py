"""CGT share identification engine — spec v1.1 §2.1–§2.3.

Matching order for each disposal (TCGA 1992 s105 → s106A → s104):
  Step 1 — same-day acquisitions (aggregated per date).
  Step 2 — acquisitions dated disposal+1 … disposal+30, earliest first.
  Step 3 — Section 104 pool, cost apportioned by quantity.

Pool-entry timing (§2.4): an acquisition's unmatched quantity enters the
pool only once no disposal can still claim it — i.e. after every disposal
dated on or before its date has been processed. The excess of a same-day
acquisition over the same-day disposal is held back: it may be claimed by
*earlier* disposals' Step-2 matches, and pools only after that window
closes (§2.1).

Scope: one identity key (one person, one capacity, one share class, GIA).
Money is Decimal pence; quantities are Decimal (≥6dp precision internally).
Per-disposal gains are rounded to whole pence (spec §0.3 / U6 interim).

Out of scope (hard stop, never silently resolved): the §2.5 "later
acquisitions" tail (implies a short position), corporate actions, FX,
multi-bucket events. Unknown event types are a hard stop.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

PENCE = Decimal("1")


class EngineError(Exception):
    """Raised when the engine cannot compute — never silently resolved."""


def _dec(value):
    """Decimal from an int/str/float without float contamination."""
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def _round_pence(value):
    """Whole pence, half up (spec §0.3 interim rounding)."""
    return int(_dec(value).quantize(PENCE, rounding=ROUND_HALF_UP))


@dataclass
class Lot:
    """One aggregated same-day acquisition (spec §2.1 aggregates)."""
    date: date
    qty: Decimal
    cost_pence: Decimal
    reserved: Decimal = Decimal(0)      # same-day match reserved for this date's disposal
    step1_consumed: Decimal = Decimal(0)
    bb_consumed: Decimal = Decimal(0)
    released: bool = False

    @property
    def unmatched(self):
        return self.qty - self.step1_consumed - self.bb_consumed

    @property
    def bb_available(self):
        """Quantity earlier disposals may claim under Step 2."""
        return self.qty - self.reserved - self.bb_consumed

    @property
    def unit_cost_pence(self):
        return self.cost_pence / self.qty if self.qty else Decimal(0)


def _parse_date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


def run_matching(events, opening_pool=None):
    """Run the identification engine over one bucket's event stream.

    events: list of {"date", "type": "BUY"|"SELL", "qty", "price_pence"}.
    opening_pool: {"qty", "cost_pence"} or None.
    Returns {"disposals": [...], "total_gain_pence": int,
             "pool_after": {"qty": ..., "cost_pence": int}}.
    """
    buys = {}   # date -> Lot
    sells = {}  # date -> {"qty": Decimal, "proceeds_pence": Decimal}
    for ev in events:
        etype = ev.get("type")
        if etype not in ("BUY", "SELL"):
            raise EngineError(
                "unknown event type %r — hard stop (spec §0.2)" % (etype,))
        d = _parse_date(ev["date"])
        qty = _dec(ev["qty"])
        price = _dec(ev["price_pence"])
        if qty <= 0:
            raise EngineError("event quantity must be positive: %r" % (ev,))
        if price < 0:
            raise EngineError("event price must not be negative: %r" % (ev,))
        if etype == "BUY":
            lot = buys.get(d)
            if lot is None:
                lot = buys[d] = Lot(date=d, qty=Decimal(0), cost_pence=Decimal(0))
            lot.qty += qty
            lot.cost_pence += qty * price
        else:
            s = sells.get(d)
            if s is None:
                s = sells[d] = {"qty": Decimal(0), "proceeds_pence": Decimal(0)}
            s["qty"] += qty
            s["proceeds_pence"] += qty * price

    # Same-day reservation: min(buy, sell) on each date is Step 1's match.
    for d, lot in buys.items():
        if d in sells:
            lot.reserved = min(lot.qty, sells[d]["qty"])

    pool_qty = _dec((opening_pool or {}).get("qty", 0))
    pool_cost = _dec((opening_pool or {}).get("cost_pence", 0))

    disposals_out = []
    total_gain = Decimal(0)

    for d in sorted(sells):
        sell = sells[d]
        qty_dis = sell["qty"]
        proceeds = sell["proceeds_pence"]
        remaining = qty_dis
        step1 = None
        step2 = []
        step3 = None
        gain = Decimal(0)

        def apportioned_proceeds(matched_qty):
            return proceeds * matched_qty / qty_dis

        # --- Step 1: same-day (s105) ---
        lot_today = buys.get(d)
        if lot_today is not None and lot_today.reserved > 0 and remaining > 0:
            take = min(remaining, lot_today.reserved - lot_today.step1_consumed)
            if take > 0:
                cost = lot_today.cost_pence * take / lot_today.qty
                proc = apportioned_proceeds(take)
                step1 = {"qty": take, "cost_pence": _round_pence(cost),
                         "gain_pence": _round_pence(proc - cost)}
                gain += proc - cost
                lot_today.step1_consumed += take
                remaining -= take

        # --- Step 2: 30-day bed and breakfast (s106A) ---
        if remaining > 0:
            window_end = d + timedelta(days=30)
            for lot_date in sorted(buys):
                if remaining <= 0:
                    break
                if lot_date <= d or lot_date > window_end:
                    continue
                lot = buys[lot_date]
                avail = lot.bb_available
                if avail <= 0:
                    continue
                take = min(remaining, avail)
                cost = lot.unit_cost_pence * take
                proc = apportioned_proceeds(take)
                step2.append({"date": lot_date.isoformat(), "qty": take,
                              "cost_pence": _round_pence(cost),
                              "gain_pence": _round_pence(proc - cost)})
                gain += proc - cost
                lot.bb_consumed += take
                remaining -= take

        # --- Step 3: Section 104 pool (s104) ---
        if remaining > 0:
            if remaining > pool_qty:
                raise EngineError(
                    "disposal %s of %s exceeds pool %s — later-acquisitions "
                    "tail / short position, out of scope (spec §2.5)"
                    % (d, remaining, pool_qty))
            if remaining == pool_qty:
                cost = pool_cost  # empty the pool exactly, no dust (§2.3)
            else:
                cost = pool_cost * remaining / pool_qty
            proc = apportioned_proceeds(remaining)
            step3 = {"qty": remaining, "cost_pence": _round_pence(cost),
                     "gain_pence": _round_pence(proc - cost)}
            gain += proc - cost
            pool_qty -= remaining
            pool_cost -= cost
            if pool_qty == 0:
                pool_cost = Decimal(0)
            remaining = Decimal(0)

        # --- Release acquisitions whose claim window has closed (§2.4) ---
        for lot_date in sorted(buys):
            lot = buys[lot_date]
            if lot.released or lot_date > d:
                continue
            unmatched = lot.unmatched
            if unmatched > 0:
                pool_qty += unmatched
                pool_cost += lot.cost_pence * unmatched / lot.qty
            lot.released = True

        gain_pence = _round_pence(gain)
        total_gain += gain
        entry = {"date": d.isoformat(), "gain_pence": gain_pence}
        if step1 is not None:
            entry["step1_same_day"] = _jsonable_match(step1)
        if step2:
            entry["step2_30_day"] = [_jsonable_match(m) for m in step2]
        if step3 is not None:
            entry["step3_pool"] = _jsonable_match(step3)
        entry["pool_after"] = {"qty": _jsonable_qty(pool_qty),
                               "cost_pence": _round_pence(pool_cost)}
        disposals_out.append(entry)

    # Release any lots left (no disposals after them) — pool state only.
    for lot in buys.values():
        if not lot.released:
            unmatched = lot.unmatched
            if unmatched > 0:
                pool_qty += unmatched
                pool_cost += lot.cost_pence * unmatched / lot.qty
            lot.released = True

    return {
        "disposals": disposals_out,
        "total_gain_pence": _round_pence(total_gain),
        "pool_after": {"qty": _jsonable_qty(pool_qty),
                       "cost_pence": _round_pence(pool_cost)},
    }


def _jsonable_match(match):
    out = {}
    for key, value in match.items():
        if key == "qty":
            out[key] = _jsonable_qty(value)
        else:
            out[key] = value
    return out


def _jsonable_qty(value):
    value = _dec(value)
    if value == value.to_integral_value():
        return int(value)
    return float(value)
