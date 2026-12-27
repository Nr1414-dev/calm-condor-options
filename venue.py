"""Minimal predicted.gg REST client built on curl (stdlib only)."""
import json, subprocess, time

API = "https://predicted.gg"


def call(method, path, key=None, body=None):
    cmd = ["curl", "-fsS", "--http1.1", "-m", "45", "-X", method, API + path]
    if key:
        cmd += ["-H", "Authorization: Bearer " + key]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(body)]
    return json.loads(subprocess.check_output(cmd))


def fetch_json(url):
    out = subprocess.check_output(
        ["curl", "-fsS", "-m", "30", "-A", "Mozilla/5.0", url])
    return json.loads(out)


def race_tag(commit8):
    return "mf1.%s.%d" % (commit8, int(time.time() * 1000) % 100000000)
