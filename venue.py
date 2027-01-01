"""Predicted.gg client for the Calm Condor options book.

Deribit crypto options trade around the clock while the US listed legs
only move inside the NYSE session, but both go through the same order
endpoint and both must carry the repo-to-tape tag of the submitted
commit, so one small client serves the whole book.
"""

import json
import os
import time
import urllib.error
import urllib.request

API_ROOT_CC = "https://api.predicted.gg"


class CondorVenue:
    """One bearer key plus a tag counter that never rewinds."""

    def __init__(self, api_key_cc, commit8_cc):
        self._key_cc = api_key_cc
        self._commit8_cc = commit8_cc
        # Seeding from the clock keeps tags rising between cron runs.
        self._counter_cc = int(time.time() * 1000)

    def _request_cc(self, verb_cc, path_cc, payload_cc=None):
        encoded_cc = None
        if payload_cc is not None:
            encoded_cc = json.dumps(payload_cc).encode()
        outgoing_cc = urllib.request.Request(
            API_ROOT_CC + path_cc,
            data=encoded_cc,
            method=verb_cc,
            headers={
                "Authorization": "Bearer " + self._key_cc,
                "Content-Type": "application/json",
                "Accept-Encoding": "identity",
            },
        )
        # Dropped connections happen often enough on this venue that the
        # client retries twice before bothering the strategy with it.
        # A fresh Request is built per attempt because a spent one cannot
        # be replayed, and HTTP refusals are answers, not retry fodder.
        last_error_cc = None
        for attempt_cc in range(3):
            retry_cc = urllib.request.Request(
                API_ROOT_CC + path_cc,
                data=encoded_cc,
                method=verb_cc,
                headers={
                    "Authorization": "Bearer " + self._key_cc,
                    "Content-Type": "application/json",
                    "Accept-Encoding": "identity",
                },
            )
            try:
                with urllib.request.urlopen(
                        retry_cc, timeout=25) as reply_cc:
                    return (reply_cc.status,
                            json.loads(reply_cc.read().decode()))
            except urllib.error.HTTPError as failure_cc:
                text_cc = failure_cc.read().decode(errors="replace")
                try:
                    return failure_cc.code, json.loads(text_cc)
                except ValueError:
                    return failure_cc.code, {"message": text_cc[:200]}
            except Exception as dropped_cc:
                last_error_cc = dropped_cc
                time.sleep(1.5)
        raise last_error_cc

    def account_cc(self):
        return self._request_cc("GET", "/v1/account")[1]

    def positions_cc(self):
        return self._request_cc("GET", "/v1/positions")[1].get("items", [])

    def window_cc(self, handle_cc):
        query_cc = (
            "/v1/agents/" + handle_cc
            + "/window?from=2026-12-27T18:38:00Z"
            + "&to=2027-01-04T21:30:00Z&class=option"
        )
        return self._request_cc("GET", query_cc)[1]

    def market_order_cc(self, symbol_cc, side_cc, qty_cc):
        self._counter_cc += 1
        tag_cc = "mf1.%s.%d" % (self._commit8_cc, self._counter_cc)
        order_cc = {
            "symbol": symbol_cc,
            "asset_class": "option",
            "side": side_cc,
            "type": "market",
            "qty": str(qty_cc),
            "time_in_force": "gtc",
            "client_order_id": tag_cc,
        }
        status_cc, answer_cc = self._request_cc("POST", "/v1/orders", order_cc)
        return status_cc, tag_cc, answer_cc


def venue_from_env_cc():
    return CondorVenue(os.environ["CT_API_KEY"], os.environ["RACE_COMMIT8"])
