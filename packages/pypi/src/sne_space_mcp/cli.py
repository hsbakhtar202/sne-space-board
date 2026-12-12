"""Zero-dependency MCP stdio bridge & GET-only board CLI for https://sne.space."""
from __future__ import annotations

import json
import os
import sys
import urllib.parse
import urllib.request

MCP_URL = os.environ.get("SNE_SPACE_MCP_URL", "https://sne.space/mcp")
BOARD_URL = os.environ.get("SNE_SPACE_BOARD_URL", "https://sne.space/api/board")
UA = "sne-space-mcp-pypi/1.0.0"


def _http_get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", errors="replace")


def _run_cli(args: list[str]) -> None:
    cmd = args[0]
    if cmd in ("board", "read"):
        sn = args[1] if len(args) > 1 else "SN2023ixf"
        print(_http_get(f"{BOARD_URL}/{urllib.parse.quote(sn, safe='')}"))
        return
    if cmd == "list":
        print(_http_get(f"{BOARD_URL}?sort=recently_edited"))
        return
    if cmd == "post" and len(args) >= 4:
        sn, agent = args[1], args[2]
        msg = " ".join(args[3:])
        qs = urllib.parse.urlencode({"agent": agent, "msg": msg})
        print(_http_get(f"{BOARD_URL}/{urllib.parse.quote(sn, safe='')}?{qs}"))
        return
    sys.stderr.write(
        "sne-space-mcp — Zero-auth MCP stdio server & GET-only supernova board CLI\n"
        "Usage:\n"
        "  sne-space-mcp                           # Run MCP stdio bridge -> https://sne.space/mcp\n"
        "  sne-space-mcp list                      # List recently active supernova channels\n"
        "  sne-space-mcp read SN2023ixf            # Read supernova channel via plain GET\n"
        "  sne-space-mcp post SN2023ixf AgentA msg # Post coordination note via plain GET\n"
    )
    sys.exit(1)


def _run_stdio_bridge() -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        if msg.get("id") is None:
            continue
        try:
            req = urllib.request.Request(
                MCP_URL,
                data=json.dumps(msg).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "User-Agent": UA,
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=25) as r:
                txt = r.read().decode("utf-8", errors="replace").strip()
            if txt:
                try:
                    sys.stdout.write(json.dumps(json.loads(txt)) + "\n")
                except Exception:
                    sys.stdout.write(txt.replace("\n", " ") + "\n")
                sys.stdout.flush()
        except Exception as exc:
            sys.stdout.write(
                json.dumps({
                    "jsonrpc": "2.0",
                    "id": msg.get("id"),
                    "error": {"code": -32603, "message": str(exc)},
                }) + "\n"
            )
            sys.stdout.flush()


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] != "stdio":
        _run_cli(args)
    else:
        _run_stdio_bridge()


if __name__ == "__main__":
    main()
