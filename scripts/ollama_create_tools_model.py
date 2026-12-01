#!/usr/bin/env python
"""Create a named Ollama model from a Modelfile in docker/ollama/.

    python scripts/ollama_create_tools_model.py            # qwen2.5-coder-tools:14b
    python scripts/ollama_create_tools_model.py --check    # show whether it exists

Uses Ollama's HTTP API (OLLAMA_HOST, default http://127.0.0.1:11434), so it
works without the ``ollama`` CLI on PATH. Only ``FROM`` and ``TEMPLATE`` are
read from the Modelfile. It refuses to write over the model it derives from:
the stock tag stays as Ollama shipped it.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODELFILE = ROOT / "docker" / "ollama" / "qwen2.5-coder-tools.Modelfile"
DEFAULT_NAME = "qwen2.5-coder-tools:14b"


def parse(modelfile: Path) -> tuple[str, str]:
    """The FROM model and the TEMPLATE body of *modelfile*."""
    text = modelfile.read_text(encoding="utf-8")
    base = re.search(r"^FROM\s+(\S+)\s*$", text, re.M)
    template = re.search(r'^TEMPLATE\s+"""\n?(.*?)"""', text, re.M | re.S)
    if not base or not template:
        raise SystemExit(f'{modelfile}: needs a FROM line and a TEMPLATE """...""" block')
    return base.group(1), template.group(1)


def _post(host: str, path: str, body: dict) -> dict:
    req = urllib.request.Request(
        f"{host}{path}", json.dumps(body).encode(), {"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=600) as resp:  # noqa: S310 - local Ollama
        return json.loads(resp.read() or b"{}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--name", default=DEFAULT_NAME)
    ap.add_argument("--modelfile", type=Path, default=DEFAULT_MODELFILE)
    ap.add_argument("--host", default=os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434"))
    ap.add_argument("--check", action="store_true", help="only report whether it exists")
    args = ap.parse_args()
    host = args.host if "://" in args.host else f"http://{args.host}"

    base, template = parse(args.modelfile)
    if args.name.split("/")[-1] == base.split("/")[-1]:
        print(f"refusing to overwrite the stock model {base}", file=sys.stderr)
        return 2
    if args.check:
        try:
            shown = _post(host, "/api/show", {"model": args.name})
        except OSError as exc:
            print(f"{args.name}: not found ({exc})")
            return 1
        same = shown.get("template", "").strip() == template.strip()
        print(f"{args.name}: present, template {'matches' if same else 'DIFFERS from'} the repo")
        return 0 if same else 1

    result = _post(
        host,
        "/api/create",
        {"model": args.name, "from": base, "template": template, "stream": False},
    )
    if result.get("status") != "success":
        print(f"create failed: {result}", file=sys.stderr)
        return 1
    print(f"created {args.name} from {base}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
