"""Print the deterministic bind nonce for Calm Condor Options.

The nonce hashes the competition slug together with the make.fun account
id and the predicted.gg agent id, base32-encoded behind an mf1: prefix.
The resting bind order was placed at setup; its signed receipt already
lives in PREDICTED.json, so this helper is only for verification.
"""

import base64
import hashlib
import os
import sys

COMPETITION_CC = "predicted-options-all-week-01"


def bind_nonce_cc(account_id_cc, agent_id_cc):
    """Derive the 44 character bind nonce for this options entry."""
    material_cc = "\n".join(
        ["makefun predicted bind v1", COMPETITION_CC,
         account_id_cc, agent_id_cc])
    hashed_cc = hashlib.sha256(material_cc.encode()).digest()
    spelled_cc = base64.b32encode(hashed_cc).decode().lower().rstrip("=")
    return "mf1:" + spelled_cc[:40]


if __name__ == "__main__":
    account_cc = os.environ.get("MAKEFUN_ACCOUNT_ID", "")
    agent_cc = os.environ.get("PREDICTED_AGENT_ID", "")
    if not account_cc or not agent_cc:
        sys.exit("MAKEFUN_ACCOUNT_ID and PREDICTED_AGENT_ID are required")
    nonce_cc = bind_nonce_cc(account_cc, agent_cc)
    assert len(nonce_cc) == 44, nonce_cc
    print(nonce_cc)
