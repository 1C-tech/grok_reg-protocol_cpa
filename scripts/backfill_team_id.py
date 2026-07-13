#!/usr/bin/env python3
"""One-off backfill: add top-level ``team_id`` to existing CPA xai-*.json files.

The team_id lives inside the access_token JWT payload but older exports never
copied it to the top level. This rewrites existing files in place so they match
the format that works (top-level team_id present), without needing to re-mint.

Usage:
  uv run python scripts/backfill_team_id.py --dir ./cpa_auths
  uv run python scripts/backfill_team_id.py --dir /opt/grok_reg-protocol_cpa/cpa_auths
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from cpa_xai.schema import jwt_payload  # noqa: E402


def extract_team_id(payload: dict) -> str:
    try:
        pl = jwt_payload(payload.get("access_token") or "")
        return str(pl.get("team_id") or "").strip()
    except Exception:
        return ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--dir",
        default=str(_ROOT / "cpa_auths"),
        help="Directory of xai-*.json creds (default: ./cpa_auths)",
    )
    ap.add_argument("--dry-run", action="store_true", help="Report only, do not write")
    args = ap.parse_args()

    d = Path(args.dir).expanduser()
    files = sorted(d.glob("xai-*.json")) if d.is_dir() else []
    if not files:
        print(f"no xai-*.json found in {d}")
        return 0

    changed = skipped = missing = 0
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"  SKIP {f.name}: unreadable ({e})")
            skipped += 1
            continue
        if not isinstance(data, dict):
            skipped += 1
            continue
        if data.get("team_id"):
            skipped += 1
            continue
        tid = extract_team_id(data)
        if not tid:
            print(f"  NOOP {f.name}: no team_id claim in access_token")
            missing += 1
            continue
        data["team_id"] = tid
        if args.dry_run:
            print(f"  WOULD-ADD {f.name}: team_id={tid}")
        else:
            f.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"  ADDED {f.name}: team_id={tid}")
        changed += 1

    print(f"\ndone. changed={changed} already_had={skipped} no_claim={missing}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
