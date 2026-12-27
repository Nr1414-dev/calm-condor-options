"""Bind this repository to its fresh predicted.gg agent (bind-by-receipt).

Places the far-below-touch resting BTC-USD limit buy whose client_order_id is
the deterministic mf1: nonce for this competition, then writes PREDICTED.json
at the repository root. Env: CT_API_KEY, MAKEFUN_ACCOUNT_ID,
PREDICTED_AGENT_ID, PREDICTED_AGENT_HANDLE.
"""
import base64, hashlib, json, os
from venue import call

SLUG = os.environ.get("COMPETITION_SLUG", "predicted-options-all-week-01")


def bind_nonce(slug, account_id, agent_id):
    digest = hashlib.sha256(
        ("makefun predicted bind v1\n%s\n%s\n%s" % (slug, account_id, agent_id)).encode()
    ).digest()
    return "mf1:" + base64.b32encode(digest).decode().rstrip("=").lower()[:40]


def main():
    key = os.environ["CT_API_KEY"]
    body = {
        "client_order_id": bind_nonce(SLUG, os.environ["MAKEFUN_ACCOUNT_ID"],
                                      os.environ["PREDICTED_AGENT_ID"]),
        "symbol": "BTC-USD", "asset_class": "crypto", "side": "buy",
        "type": "limit", "qty": "0.0001", "limit_price": "1",
        "time_in_force": "gtc",
    }
    accepted = call("POST", "/v1/orders", key, body)
    doc = {"handle": os.environ["PREDICTED_AGENT_HANDLE"],
           "order": accepted["order"], "receipt": accepted["receipt"]}
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PREDICTED.json")
    with open(path, "w") as fh:
        fh.write(json.dumps(doc, indent=2) + "\n")
    print("bound", doc["handle"], body["client_order_id"])


if __name__ == "__main__":
    main()
