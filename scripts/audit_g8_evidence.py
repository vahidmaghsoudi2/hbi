#!/usr/bin/env python3
"""Audit finalized G8 evidence sessions. Integrity is not acceptance."""
from __future__ import annotations
import argparse, hashlib, json, os, sys
from pathlib import Path

HEALTH_PATHS = {"/health", "/health/"}

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def safe_file(root: Path, relative: str) -> Path | None:
    p = Path(relative)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        return None
    target = root / p
    if any(part.is_symlink() for part in [root, *target.parents, target] if part.exists()):
        return None
    try:
        if target.resolve().parent != root.resolve() and root.resolve() not in target.resolve().parents:
            return None
    except OSError:
        return None
    return target

def audit_session(session: Path) -> dict:
    result = {"session": session.name, "integrity": "FAIL", "operational_http": False, "acceptance": "NOT_VERIFIED", "errors": [], "http_summary": {}}
    if session.is_symlink() or not session.is_dir():
        result["errors"].append("session path is not a regular directory")
        return result
    metadata_path, manifest_path, readback_path = (session / x for x in ("session-metadata.json", "integrity-manifest.json", "database-readback.json"))
    try:
        meta = json.loads(metadata_path.read_text(encoding="utf-8"))
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        readback = json.loads(readback_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        result["errors"].append(f"required JSON missing/invalid: {type(exc).__name__}")
        return result
    sid = meta.get("session_id")
    if not sid or sid != manifest.get("session_id") or sid != session.name:
        result["errors"].append("session id mismatch")
    sha = meta.get("code_sha")
    if not isinstance(sha, str) or len(sha) != 40 or sha != manifest.get("code_sha"):
        result["errors"].append("code SHA mismatch/invalid")
    if meta.get("status") != "FINALIZED":
        result["errors"].append("metadata status not FINALIZED")
    if readback.get("database_integrity_check") != "ok" or not isinstance(readback.get("tables"), dict):
        result["errors"].append("database readback integrity/shape invalid")
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        result["errors"].append("manifest artifact list missing/empty")
    else:
        seen = set()
        for item in artifacts:
            rel = item.get("path") if isinstance(item, dict) else None
            if not isinstance(rel, str) or rel in seen:
                result["errors"].append("artifact path invalid or duplicated")
                continue
            seen.add(rel)
            target = safe_file(session, rel)
            if target is None or not target.is_file():
                result["errors"].append(f"unsafe/missing artifact: {rel}")
                continue
            if target.stat().st_size != item.get("size_bytes") or sha256(target) != item.get("sha256"):
                result["errors"].append(f"artifact size/hash mismatch: {rel}")
        if "database-readback.json" not in seen:
            result["errors"].append("manifest does not cover database readback")
    raw_files = meta.get("raw_http_files", [])
    if not isinstance(raw_files, list):
        result["errors"].append("raw HTTP file list invalid")
        raw_files = []
    for rel in raw_files:
        if not isinstance(rel, str):
            result["errors"].append("raw HTTP artifact path invalid")
            continue
        if rel not in seen:
            result["errors"].append(f"raw HTTP artifact not covered by integrity manifest: {rel}")
    counts = {}
    non_health = 0
    for rel in raw_files:
        target = safe_file(session, rel)
        if target is None or not target.is_file():
            result["errors"].append(f"unsafe/missing raw HTTP artifact: {rel}")
            continue
        try:
            obj = json.loads(target.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            result["errors"].append(f"raw HTTP artifact invalid JSON: {rel}")
            continue
        req, resp = obj.get("request", {}), obj.get("response", {})
        if obj.get("schema") != "hbi.g8.raw-http.v1" or not obj.get("request_id") or not req.get("complete") or not resp.get("started") or not resp.get("complete") or not isinstance(resp.get("status"), int):
            result["errors"].append(f"raw HTTP capture incomplete: {rel}")
            continue
        method = str(req.get("method", "UNKNOWN")).upper()
        route = str(req.get("path", req.get("route", "UNKNOWN"))).strip() or "UNKNOWN"
        status = str(resp.get("status"))
        key = f"{method} {route} {status}"
        counts[key] = counts.get(key, 0) + 1
        if route not in HEALTH_PATHS and route != "UNKNOWN" and route.startswith("/") and route != "/":
            non_health += 1
    result["http_summary"] = counts
    result["operational_http"] = non_health > 0
    if not raw_files:
        result["errors"].append("no raw HTTP evidence listed")
    result["integrity"] = "PASS" if not result["errors"] else "FAIL"
    result["acceptance"] = "NOT_VERIFIED"
    return result

def audit(root: Path) -> dict:
    root = root.resolve()
    sessions = sorted(p for p in root.iterdir() if p.is_dir() and not p.is_symlink()) if root.is_dir() and not root.is_symlink() else []
    reports = [audit_session(p) for p in sessions]
    return {"root": str(root), "session_count": len(reports), "sessions": reports,
            "overall_integrity": "PASS" if reports and all(r["integrity"] == "PASS" for r in reports) else "FAIL",
            "overall_operational_http": "PASS" if reports and all(r["operational_http"] for r in reports) else "FAIL",
            "g8_acceptance": "NOT_VERIFIED"}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence_root", type=Path)
    parser.add_argument("--require-operational", action="store_true")
    parser.add_argument("--json-out", type=Path)
    parser.add_argument("--md-out", type=Path)
    args = parser.parse_args()
    report = audit(args.evidence_root)
    text = json.dumps(report, indent=2, ensure_ascii=False)
    print(text)
    if args.json_out: args.json_out.write_text(text + "\n", encoding="utf-8")
    if args.md_out:
        lines = ["# G8 Evidence Audit", "", f"- Sessions: {report['session_count']}", f"- Integrity: {report['overall_integrity']}", f"- Operational HTTP: {report['overall_operational_http']}", "- Acceptance: NOT VERIFIED", ""]
        for s in report["sessions"]:
            lines += [f"## {s['session']}", f"- Integrity: {s['integrity']}", f"- Operational HTTP: {'YES' if s['operational_http'] else 'NO'}", f"- Errors: {', '.join(s['errors']) or 'None'}", ""]
        args.md_out.write_text("\n".join(lines), encoding="utf-8")
    if report["overall_integrity"] != "PASS": return 2
    if args.require_operational and report["overall_operational_http"] != "PASS": return 3
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
