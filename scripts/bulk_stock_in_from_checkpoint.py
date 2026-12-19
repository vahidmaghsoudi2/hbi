#!/usr/bin/env python3
"""Stock-in quantities for products created by bulk_product_intake.py.

Dry-run by default. Requires:
  - checkpoint JSON from bulk_product_intake (CREATED / EXISTING rows with product_id)
  - stock CSV: source_key,quantity,purchase_price_usd,fx_rate_usd_to_irr[,note]
  - env HBI_ACCESS_TOKEN (admin) when --apply

Does not open the database. Uses POST /api/v1/inventory/stock-in only.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit


def load_checkpoint(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if "rows" not in data:
        raise ValueError("checkpoint missing rows")
    return data


def load_stock_csv(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        required = {"source_key", "quantity", "purchase_price_usd", "fx_rate_usd_to_irr"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise ValueError(f"stock CSV must include columns: {sorted(required)}")
        rows = []
        for i, row in enumerate(reader, start=2):
            key = (row.get("source_key") or "").strip()
            if not key:
                raise ValueError(f"line {i}: empty source_key")
            qty = int(str(row["quantity"]).strip())
            if qty <= 0:
                raise ValueError(f"line {i}: quantity must be positive")
            price = float(str(row["purchase_price_usd"]).strip())
            fx = float(str(row["fx_rate_usd_to_irr"]).strip())
            if price < 0 or fx <= 0:
                raise ValueError(f"line {i}: invalid price or fx")
            rows.append(
                {
                    "source_key": key,
                    "quantity": qty,
                    "purchase_price_usd": price,
                    "fx_rate_usd_to_irr": fx,
                    "note": (row.get("note") or "").strip() or None,
                }
            )
        return rows


def resolve_product_id(checkpoint: dict[str, Any], source_key: str) -> str:
    item = checkpoint.get("rows", {}).get(source_key) or {}
    state = item.get("state")
    pid = item.get("product_id") or item.get("selected_product_id")
    if state in {"CREATED", "EXISTING"} and pid:
        return str(pid)
    raise ValueError(
        f"{source_key}: no usable product_id in checkpoint (state={state!r}). "
        "Run bulk_product_intake.py --apply first."
    )


def post_json(base_url: str, token: str, path: str, body: dict[str, Any]) -> tuple[int, Any]:
    req = urllib.request.Request(
        base_url.rstrip("/") + path,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        try:
            parsed = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            parsed = {"detail": raw[:2000]}
        return exc.code, parsed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Batch stock-in from intake checkpoint")
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--stock-csv", type=Path, required=True)
    parser.add_argument("--base-url", required=True, help="e.g. http://127.0.0.1:8000")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)

    parts = urlsplit(args.base_url.rstrip("/"))
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise SystemExit("invalid --base-url")
    if parts.scheme != "https" and parts.hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise SystemExit("HTTPS required for non-local targets")

    checkpoint = load_checkpoint(args.checkpoint)
    stock_rows = load_stock_csv(args.stock_csv)
    plan = []
    for row in stock_rows:
        pid = resolve_product_id(checkpoint, row["source_key"])
        plan.append({**row, "product_id": pid})

    print(json.dumps({"dry_run": not args.apply, "count": len(plan), "plan": plan}, ensure_ascii=False, indent=2))
    if not args.apply:
        print("DRY RUN: no stock-in sent. Re-run with --apply after approval.", file=sys.stderr)
        return 0

    token = os.getenv("HBI_ACCESS_TOKEN", "").strip()
    if not token:
        raise SystemExit("HBI_ACCESS_TOKEN is required for --apply")

    results = []
    for item in plan:
        body = {
            "product_id": item["product_id"],
            "quantity": item["quantity"],
            "purchase_price_usd": item["purchase_price_usd"],
            "fx_rate_usd_to_irr": item["fx_rate_usd_to_irr"],
        }
        if item.get("note"):
            body["note"] = item["note"]
        status, response = post_json(args.base_url, token, "/api/v1/inventory/stock-in", body)
        results.append({"source_key": item["source_key"], "http_status": status, "response": response})
        if status >= 300:
            print(json.dumps({"failed": results[-1]}, ensure_ascii=False, indent=2))
            return 2

    print(json.dumps({"ok": True, "results": results}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
