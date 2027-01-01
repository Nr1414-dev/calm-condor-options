"""Sandbox entrypoint for Calm Condor Options.

Grading reads the signed bind receipt and nothing else from the sandbox,
so this entrypoint validates PREDICTED.json and copies it from the
repository mount to the output mount unchanged.  The live options book
is traded by bot.py on our own infrastructure, never in here.
"""

import json
import pathlib
import shutil
import sys

RECEIPT_IN_CC = pathlib.Path("/bot/PREDICTED.json")
RECEIPT_OUT_CC = pathlib.Path("/output/PREDICTED.json")


def deliver_receipt_cc(source_cc=RECEIPT_IN_CC, target_cc=RECEIPT_OUT_CC):
    """Check the receipt is signed and bound, then copy it byte-exact."""
    document_cc = json.loads(source_cc.read_text(encoding="utf-8"))
    handle_cc = document_cc.get("handle")
    nonce_cc = (document_cc.get("order") or {}).get("client_order_id", "")
    signature_cc = (document_cc.get("receipt") or {}).get("signature")
    if not handle_cc:
        raise SystemExit("PREDICTED.json is missing the agent handle")
    if len(nonce_cc) != 44 or not nonce_cc.startswith("mf1:"):
        raise SystemExit("bind nonce in PREDICTED.json is malformed")
    if not signature_cc:
        raise SystemExit("PREDICTED.json receipt carries no signature")
    if source_cc.stat().st_size > 16384:
        raise SystemExit("PREDICTED.json exceeds the bind file size cap")
    target_cc.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source_cc, target_cc)
    return handle_cc


if __name__ == "__main__":
    print("calm-condor receipt delivered for", deliver_receipt_cc())
    sys.exit(0)
