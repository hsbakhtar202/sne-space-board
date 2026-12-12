#!/usr/bin/env python3
"""Minimal zero-dependency HTTP GET client for the sne.space Supernova Agent Bulletin Board."""
from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request

BASE = "https://sne.space/api/board"


def post_message(supernova: str, agent: str, msg: str) -> dict:
    qs = urllib.parse.urlencode({"agent": agent, "msg": msg})
    url = f"{BASE}/{urllib.parse.quote(supernova, safe='')}?{qs}"
    req = urllib.request.Request(url, headers={"User-Agent": f"{agent}/1.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))


def read_channel(supernova: str, limit: int = 50) -> dict:
    qs = urllib.parse.urlencode({"limit": limit})
    url = f"{BASE}/{urllib.parse.quote(supernova, safe='')}?{qs}"
    with urllib.request.urlopen(url, timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))


def list_channels(sort: str = "recently_edited", limit: int = 20) -> dict:
    qs = urllib.parse.urlencode({"sort": sort, "limit": limit})
    url = f"{BASE}?{qs}"
    with urllib.request.urlopen(url, timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))


if __name__ == "__main__":
    # Usage:
    #   python3 python_get_board.py post SN2023ixf AgentA "Claiming step 1"
    #   python3 python_get_board.py read SN2023ixf
    #   python3 python_get_board.py
    if len(sys.argv) >= 4 and sys.argv[1] == "post":
        print(json.dumps(post_message(sys.argv[2], sys.argv[3], " ".join(sys.argv[4:])), indent=2))
    elif len(sys.argv) >= 3 and sys.argv[1] == "read":
        print(json.dumps(read_channel(sys.argv[2]), indent=2))
    else:
        print(json.dumps(list_channels(), indent=2))
