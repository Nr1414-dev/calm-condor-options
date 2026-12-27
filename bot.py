"""Calm Condor Options: defined-risk iron condors, US + crypto options.

Four small iron condors (BTC and ETH on Deribit expiring 8 Jan 2027,
SPY and QQQ listed options expiring 15 Jan 2027): sell the ~12% (crypto)
or ~4% (index) out-of-the-money put and call, buy the next wing out.
Premium decays steadily while spot stays inside the wings; the bought
wings cap the loss on every leg, so no leg can liquidate the account.
Long wings are ordered before the short legs they protect. A group that
already holds positions is only topped up to its target leg sizes, and
a group established at different strikes is left alone. At least one US
listed fill also puts the race window on the NYSE trading-day grid.
Every race order is tagged mf1.<commit8>.<n>. Paper only; the API key
comes from env CT_API_KEY and is never committed.
"""
import datetime, os, sys
from venue import call, fetch_json, race_tag

# (underlying for instruments query, expiry, spot source, anchor step,
#  short-put %, long-put %, short-call %, long-call %, qty per leg)
GROUPS = [
    ("BTC-USD", "2027-01-08", "deribit:BTC", 5000, 0.88, 0.84, 1.12, 1.16, "0.3"),
    ("ETH-USD", "2027-01-08", "deribit:ETH", 100, 0.88, 0.82, 1.12, 1.18, "5"),
    ("SPY", "2027-01-15", "yahoo:SPY", 10, 0.96, 0.945, 1.04, 1.055, "2"),
    ("QQQ", "2027-01-15", "yahoo:QQQ", 10, 0.96, 0.945, 1.04, 1.055, "2"),
]


def spot(source):
    kind, name = source.split(":")
    if kind == "deribit":
        data = fetch_json("https://www.deribit.com/api/v2/public/"
                          "get_index_price?index_name=%s_usdc" % name.lower())
        return float(data["result"]["index_price"])
    data = fetch_json("https://query1.finance.yahoo.com/v8/finance/chart/"
                      "%s?interval=1d&range=5d" % name)
    return float(data["chart"]["result"][0]["meta"]["regularMarketPrice"])


def listed_options(key, underlying, expiry):
    items, cursor = [], None
    while True:
        path = ("/v1/instruments?asset_class=option&underlying=%s&limit=500"
                % underlying)
        if cursor:
            path += "&cursor=" + cursor
        page = call("GET", path, key)
        items += [i for i in page.get("items", [])
                  if i.get("expiration") == expiry and i.get("tradable")]
        cursor = page.get("next_cursor")
        if not cursor or not page.get("has_more"):
            return items


def nearest(items, option_type, target_strike):
    pool = [i for i in items if i.get("option_type") == option_type]
    if not pool:
        return None
    return min(pool, key=lambda i: abs(float(i["strike"]) - target_strike))


def place(key, commit8, symbol, side, qty):
    body = {"client_order_id": race_tag(commit8), "symbol": symbol,
            "asset_class": "option", "side": side, "type": "market",
            "qty": qty, "time_in_force": "gtc"}
    try:
        acc = call("POST", "/v1/orders", key, body)
        order = acc.get("order", {})
        print(" order", side, qty, symbol, order.get("status"),
              "filled", order.get("filled_qty"))
        return True
    except Exception as exc:  # refused (closed session, wide spread): retry later
        print(" refused", symbol, side, str(exc)[:240], file=sys.stderr)
        return False


def main():
    key = os.environ["CT_API_KEY"]
    commit8 = os.environ["RACE_COMMIT8"].lower()
    equity = float(call("GET", "/v1/account", key)["equity"])
    positions = {p["symbol"]: float(p["qty"])
                 for p in call("GET", "/v1/positions", key).get("items", [])}
    print("equity=%.2f" % equity)
    for underlying, expiry, source, step, sp, lp, sc, lc, qty in GROUPS:
        if "-" not in underlying:  # US listed: regular NYSE session only
            now = datetime.datetime.now(datetime.timezone.utc)
            minutes = now.hour * 60 + now.minute
            if now.weekday() >= 5 or not (14 * 60 + 30 <= minutes < 21 * 60):
                print(underlying, "NYSE session closed; skip")
                continue
        try:
            px = spot(source)
            anchor = round(px / step) * step
            items = listed_options(key, underlying, expiry) if "-" in underlying else []
        except Exception as exc:
            print(underlying, "data error", str(exc)[:200], file=sys.stderr)
            continue
        legs = []  # (symbol, signed target qty); wings first
        for option_type, frac, sign in (("put", lp, 1), ("call", lc, 1),
                                        ("put", sp, -1), ("call", sc, -1)):
            if items:
                inst = nearest(items, option_type, anchor * frac)
                if inst:
                    legs.append((inst["symbol"], sign * float(qty)))
            else:  # OCC symbol, strike rounded to the listed $5 grid
                strike = round(anchor * frac / 5) * 5
                symbol = "%s%s%s%08d" % (
                    underlying, expiry[2:4] + expiry[5:7] + expiry[8:10],
                    "C" if option_type == "call" else "P", strike * 1000)
                legs.append((symbol, sign * float(qty)))
        if len(legs) < 4:
            print(underlying, "only", len(legs), "listed legs; skip")
            continue
        target_symbols = {s for s, _ in legs}
        held = {s: q for s, q in positions.items()
                if s.split("-")[0].startswith(underlying.split("-")[0])
                and expiry[2:4] in s.replace("-", "")}
        foreign = [s for s in held if s not in target_symbols]
        print("%s spot=%.2f anchor=%.0f legs=%s held=%s"
              % (underlying, px, anchor, sorted(target_symbols), held))
        if foreign:
            print(" established at other strikes; leave alone", foreign)
            continue
        for symbol, target in legs:
            delta = target - positions.get(symbol, 0.0)
            if abs(delta) < 1e-9:
                continue
            amount = ("%.2f" % abs(delta)).rstrip("0").rstrip(".")
            place(key, commit8, symbol, "buy" if delta > 0 else "sell", amount)


if __name__ == "__main__":
    main()
