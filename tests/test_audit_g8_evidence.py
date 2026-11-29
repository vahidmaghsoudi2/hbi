import hashlib, json, tempfile, unittest
from pathlib import Path
from scripts.audit_g8_evidence import audit_session, audit

class AuditTests(unittest.TestCase):
    def fixture_session(self, root):
        s = root / "session1"; s.mkdir()
        (s / "database-readback.json").write_text(json.dumps({"database_integrity_check":"ok","tables":{"t":{"rows":[]}}}))
        raw = s / "raw-http"; raw.mkdir()
        (raw / "1.json").write_text(json.dumps({"schema":"hbi.g8.raw-http.v1","request_id":"id1","request":{"complete":True,"method":"GET","path":"/health"},"response":{"started":True,"complete":True,"status":200}}))
        meta = {"status":"FINALIZED","session_id":"session1","code_sha":"a"*40,"raw_http_files":["raw-http/1.json"]}
        (s / "session-metadata.json").write_text(json.dumps(meta))
        artifact_names = ["database-readback.json","raw-http/1.json","session-metadata.json"]
        artifacts=[]
        for rel in artifact_names:
            p=s/rel; artifacts.append({"path":rel,"size_bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
        (s / "integrity-manifest.json").write_text(json.dumps({"session_id":"session1","code_sha":"a"*40,"artifacts":artifacts}))
        return s
    def test_valid_health_only_session_integrity_pass_not_operational(self):
        with tempfile.TemporaryDirectory() as d:
            s=self.fixture_session(Path(d)); r=audit_session(s)
            self.assertEqual(r["integrity"],"PASS"); self.assertFalse(r["operational_http"]); self.assertEqual(r["acceptance"],"NOT_VERIFIED")
    def test_unknown_route_does_not_count_as_operational(self):
        with tempfile.TemporaryDirectory() as d:
            s=self.fixture_session(Path(d)); raw=s/"raw-http/1.json"
            obj=json.loads(raw.read_text()); obj["request"]["path"]="UNKNOWN"; obj["request"].pop("route", None); raw.write_text(json.dumps(obj))
            manifest=json.loads((s/"integrity-manifest.json").read_text())
            for item in manifest["artifacts"]:
                p=s/item["path"]; item["size_bytes"]=p.stat().st_size; item["sha256"]=hashlib.sha256(p.read_bytes()).hexdigest()
            (s/"integrity-manifest.json").write_text(json.dumps(manifest))
            r=audit_session(s); self.assertEqual(r["integrity"],"PASS"); self.assertFalse(r["operational_http"])
    def test_raw_http_artifact_must_be_manifest_covered(self):
        with tempfile.TemporaryDirectory() as d:
            s=self.fixture_session(Path(d)); manifest=json.loads((s/"integrity-manifest.json").read_text())
            manifest["artifacts"]=[item for item in manifest["artifacts"] if item["path"] != "raw-http/1.json"]
            (s/"integrity-manifest.json").write_text(json.dumps(manifest))
            r=audit_session(s)
            self.assertEqual(r["integrity"],"FAIL")
            self.assertTrue(any("not covered by integrity manifest" in e for e in r["errors"]))

    def test_hash_mismatch_detected(self):
        with tempfile.TemporaryDirectory() as d:
            s=self.fixture_session(Path(d)); (s/"database-readback.json").write_text("{}")
            self.assertEqual(audit_session(s)["integrity"],"FAIL")
    def test_session_id_mismatch_detected(self):
        with tempfile.TemporaryDirectory() as d:
            s=self.fixture_session(Path(d)); (s/"session-metadata.json").write_text(json.dumps({"status":"FINALIZED","session_id":"wrong","code_sha":"a"*40,"raw_http_files":["raw-http/1.json"]}))
            self.assertEqual(audit_session(s)["integrity"],"FAIL")
    def test_non_health_route_sets_operational(self):
        with tempfile.TemporaryDirectory() as d:
            s=self.fixture_session(Path(d)); raw=s/"raw-http/1.json"
            obj=json.loads(raw.read_text()); obj["request"]["path"]="/api/items"; raw.write_text(json.dumps(obj))
            meta=json.loads((s/"session-metadata.json").read_text()); (s/"session-metadata.json").write_text(json.dumps(meta))
            manifest=json.loads((s/"integrity-manifest.json").read_text())
            for item in manifest["artifacts"]:
                p=s/item["path"]; item["size_bytes"]=p.stat().st_size; item["sha256"]=hashlib.sha256(p.read_bytes()).hexdigest()
            (s/"integrity-manifest.json").write_text(json.dumps(manifest))
            r=audit_session(s); self.assertEqual(r["integrity"],"PASS"); self.assertTrue(r["operational_http"])
    def test_missing_readback_fails(self):
        with tempfile.TemporaryDirectory() as d:
            s=self.fixture_session(Path(d)); (s/"database-readback.json").unlink()
            self.assertEqual(audit_session(s)["integrity"],"FAIL")
    def test_root_no_sessions_is_fail(self):
        with tempfile.TemporaryDirectory() as d:
            r=audit(Path(d)); self.assertEqual(r["overall_integrity"],"FAIL"); self.assertEqual(r["session_count"],0)

if __name__ == "__main__": unittest.main()
