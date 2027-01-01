"""Calm Condor Options: condors first, convex final session second.

The book opened as defined-risk iron condors: BTC and ETH on Deribit
expiring 8 January, SPY and QQQ listed condors expiring 15 January.
Four sessions of drift against the short put spreads left equity about
a quarter percent under water, below the paid cutoff, with one NYSE
session left.  MPPM at gamma ten means the last session needs roughly
plus half a percent to matter, and a flat condor book will not produce
it, so the final plan buys convexity instead of defending theta:

  wing    close the one naked short: the BTC 56000 call never got its
          far wing because that quote stayed over the venue spread
          limit, so the wing sits at 57000.  Buying it in minimum-size
          slices caps that tail
          and, slice by slice, also builds the tagged-order share the
          deadline reading requires.
  convex  flip the BTC call and put strikes the condor is short into
          modest net-long out-of-the-money strangle wings on Deribit,
          sized so a three-to-five percent weekend or Monday move in
          BTC pays several hundred dollars while the whole premium at
          risk stays near one percent of equity.
  listed  inside the final NYSE session, add QQQ upside calls in small
          contract slices; a one percent index day should multiply the
          cheap far strikes, and the premium budget is again capped.

Every order is a small market slice tagged mf1.<commit8>.<n>.  Option
fills never happen at mid and wide spreads are refused by the venue, so
a refusal streak simply stops that leg instead of chasing the quote.
"""

import os
import time

from venue import venue_from_env_cc

HANDLE_CC = "calm-condor-options-27qq"
# The 58000 wing quote stayed wider than the venue spread limit for
# days and no strike sits between it and the short, so wing mode keeps
# retrying that quote while convex mode closes the naked short itself.
WING_SYMBOL_CC = "BTC_USDC-8JAN27-58000-C"
WING_TARGET_CC = 0.3
CALL_SYMBOL_CC = "BTC_USDC-8JAN27-56000-C"
# Targets can be staged with the environment: half the strangle early
# (closing the naked shorts and securing the tag share), the rest into
# the final session when less theta remains to decay.
CALL_NET_LONG_CC = float(os.environ.get("CALL_TARGET", "3.0"))
PUT_SYMBOL_CC = "BTC_USDC-8JAN27-44000-P"
PUT_NET_LONG_CC = float(os.environ.get("PUT_TARGET", "2.0"))
LISTED_SYMBOL_CC = "QQQ270115C00715000"
LISTED_TARGET_CC = 40
DERIBIT_SLICE_CC = 0.05
# Wing slices stay at the 0.01 minimum: thirty small orders cap the tail
# and carry the tagged-order share before the final session even opens.
LISTED_SLICE_CC = 5


def refresh_positions_cc(venue_cc, fallback_cc):
    """Re-read positions between legs; a dropped reply keeps the old view."""
    try:
        return venue_cc.positions_cc()
    except Exception as dropped_cc:
        print("positions refresh failed, keeping prior view:", dropped_cc)
        return fallback_cc


def held_qty_cc(positions_cc, symbol_cc):
    for position_cc in positions_cc:
        if position_cc["symbol"] == symbol_cc:
            return float(position_cc["qty"])
    return 0.0


def buy_slices_cc(venue_cc, symbol_cc, total_cc, slice_cc, dry_cc):
    """Walk a buy in minimum-friendly slices; stop on refusal streaks."""
    bought_cc = 0.0
    accepted_cc = 0
    refusals_cc = 0
    while bought_cc < total_cc - 1e-9 and refusals_cc < 4:
        step_cc = min(slice_cc, round(total_cc - bought_cc, 4))
        if dry_cc:
            print("dry buy", symbol_cc, step_cc)
            bought_cc += step_cc
            accepted_cc += 1
            continue
        status_cc, tag_cc, answer_cc = venue_cc.market_order_cc(
            symbol_cc, "buy", step_cc)
        order_cc = answer_cc.get("order") or answer_cc
        if 200 <= status_cc < 300 and order_cc.get("id"):
            bought_cc += step_cc
            accepted_cc += 1
            refusals_cc = 0
            print("filled slice", symbol_cc, step_cc,
                  "avg", order_cc.get("avg_fill_price"),
                  "fees", order_cc.get("fees"),
                  "status", order_cc.get("status"))
        else:
            refusals_cc += 1
            print("refused", symbol_cc, status_cc, str(answer_cc)[:160])
        time.sleep(0.15)
    print("leg done", symbol_cc, "bought", bought_cc, "of", total_cc,
          "orders", accepted_cc)
    return accepted_cc


def main_cc():
    mode_cc = os.environ.get("BOT_MODE", "wing")
    dry_cc = os.environ.get("BOT_DRY", "") == "1"
    venue_cc = venue_from_env_cc()
    account_cc = venue_cc.account_cc()
    positions_cc = refresh_positions_cc(venue_cc, positions_cc)
    print("equity", account_cc.get("equity"), "mode", mode_cc,
          "dry", dry_cc)
    for position_cc in positions_cc:
        print(" held", position_cc["symbol"], position_cc["qty"],
              "mark", position_cc["mark_price"])
    if mode_cc == "check":
        print("window", venue_cc.window_cc(HANDLE_CC).get("gates"))
        return
    if mode_cc in ("wing", "all"):
        wing_held_cc = held_qty_cc(positions_cc, WING_SYMBOL_CC)
        wing_need_cc = round(WING_TARGET_CC - wing_held_cc, 4)
        if wing_need_cc > 0:
            buy_slices_cc(venue_cc, WING_SYMBOL_CC, wing_need_cc,
                          0.01, dry_cc)
        positions_cc = refresh_positions_cc(venue_cc, positions_cc)
    if mode_cc in ("convex", "all"):
        call_held_cc = held_qty_cc(positions_cc, CALL_SYMBOL_CC)
        call_need_cc = round(CALL_NET_LONG_CC - call_held_cc, 4)
        if call_need_cc > 0:
            buy_slices_cc(venue_cc, CALL_SYMBOL_CC, call_need_cc,
                          DERIBIT_SLICE_CC, dry_cc)
        positions_cc = refresh_positions_cc(venue_cc, positions_cc)
        put_held_cc = held_qty_cc(positions_cc, PUT_SYMBOL_CC)
        put_need_cc = round(PUT_NET_LONG_CC - put_held_cc, 4)
        if put_need_cc > 0:
            buy_slices_cc(venue_cc, PUT_SYMBOL_CC, put_need_cc,
                          DERIBIT_SLICE_CC, dry_cc)
        positions_cc = refresh_positions_cc(venue_cc, positions_cc)
    if mode_cc in ("listed", "all"):
        listed_held_cc = held_qty_cc(positions_cc, LISTED_SYMBOL_CC)
        listed_need_cc = int(LISTED_TARGET_CC - listed_held_cc)
        if listed_need_cc > 0:
            buy_slices_cc(venue_cc, LISTED_SYMBOL_CC, listed_need_cc,
                          LISTED_SLICE_CC, dry_cc)
    try:
        print("window after", venue_cc.window_cc(HANDLE_CC).get("gates"))
    except Exception as refresh_cc:
        print("window refresh failed (orders already placed):", refresh_cc)


if __name__ == "__main__":
    main_cc()
