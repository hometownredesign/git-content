from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from uuid import uuid4

from chatgpt_worker.queue import QueueConflict, complete, mark_handed_off, reserve_handoff
from chatgpt_worker.scripts.discover_worker_qa import discover
from chatgpt_worker.scripts.verify_evidence_artifact import EvidenceArtifactError, verify


class EvidenceArtifactTests(unittest.TestCase):
    def fixture(self, root: Path):
        job_id, lock_id = str(uuid4()), str(uuid4())
        inbox = root / "private_automation/queue/generation/current-todo"
        inbox.mkdir(parents=True)
        (inbox / "assignment.json").write_text(json.dumps({"status":"assigned","job_id":job_id}), encoding="utf-8")
        (inbox / "in-progress.json").write_text(json.dumps({
            "job_id":job_id,"lock_id":lock_id,"worker_id":"test-worker",
            "expires_at_utc":"2027-01-01T00:00:00Z"
        }), encoding="utf-8")
        jobs = root / "private_automation/queue/generation/jobs"
        jobs.mkdir(parents=True)
        (jobs / f"{job_id}.json").write_text(json.dumps({
            "job_id":job_id,"status":"assigned","result_slug":"fixture-customer"
        }), encoding="utf-8")
        evidence = root / "evidence" / job_id / f"lock-{lock_id}"
        evidence.mkdir(parents=True)
        payload = b'{"job_id":"fixture","native_qa_status":"PARTIAL"}'
        (evidence / "native-qa.json").write_bytes(payload)
        manifest = {
            "schema_version":1,"job_id":job_id,"lock_id":lock_id,
            "created_at_utc":"2026-12-13T00:00:00Z",
            "expires_at_utc":"2026-12-20T00:00:00Z",
            "files":[{"path":f"evidence/{job_id}/lock-{lock_id}/native-qa.json",
                      "byte_count":len(payload),"sha256":hashlib.sha256(payload).hexdigest()}]
        }
        (evidence / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        run = root / "results" / "fixture-customer" / f"run-{job_id}-lock-{lock_id}"
        run.mkdir(parents=True)
        (run / "native-qa.json").write_bytes(payload)
        return job_id, lock_id, evidence, inbox

    def test_discovery_returns_only_live_assignment_and_lock(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            job_id, lock_id, _, _ = self.fixture(root)
            result = discover(root, "private-commit")
            self.assertEqual(len(result["include"]), 1)
            item = result["include"][0]
            self.assertEqual(item["job_id"], job_id)
            self.assertEqual(item["lock_id"], lock_id)
            self.assertEqual(item["private_commit"], "private-commit")

    def test_verifier_checks_manifest_bytes_and_live_lock(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            job_id, lock_id, evidence, inbox = self.fixture(root)
            verify(root, root, job_id, lock_id, datetime(2026,12,13,tzinfo=timezone.utc))
            payload = (evidence / "native-qa.json").read_bytes()
            manifest = json.loads((evidence / "manifest.json").read_text())
            manifest["files"][0]["sha256"] = "0" * 64
            (evidence / "manifest.json").write_text(json.dumps(manifest))
            with self.assertRaises(EvidenceArtifactError):
                verify(root, root, job_id, lock_id)
            (inbox / "in-progress.json").write_text(json.dumps({
                "job_id":job_id,"lock_id":str(uuid4()),"expires_at_utc":"2027-01-01T00:00:00Z"
            }))
            with self.assertRaises(EvidenceArtifactError):
                verify(root, root, job_id, lock_id)

    def test_partial_delivery_can_enter_content_post_handoff_without_changing_qa_status(self):
        now = datetime(2026,12,13,tzinfo=timezone.utc)
        job_id, lock_id = str(uuid4()), str(uuid4())
        lock = {"job_id":job_id,"lock_id":lock_id,"expires_at_utc":"2026-12-14T00:00:00Z"}
        filenames = {"forty":"candidate-forty.html","landed":"candidate-landed.html","story":"candidate-story.html"}
        result = {"lock_id":lock_id,"qa_status":"PARTIAL","delivery_status":"VERIFIED","candidates":{
            slot:{"filename":filename,"qa_status":"PARTIAL","delivery_status":"VERIFIED",
                  "bytes":1,"sha256":hashlib.sha256(slot.encode()).hexdigest()}
            for slot,filename in filenames.items()
        }}
        job = {"job_id":job_id,"status":"assigned","handoff":{"status":"not_ready","content_post_batch_id":None}}
        delivered = complete(job,lock,now,result)
        self.assertEqual(delivered["status"],"completed")
        self.assertEqual(delivered["result"]["qa_status"],"PARTIAL")
        self.assertEqual(delivered["handoff"]["status"],"pending")
        reserved = reserve_handoff(delivered,"2026-1213",now)
        self.assertEqual(reserved["handoff"]["content_post_batch_id"],"2026-1213")
        handed_off = mark_handed_off(reserved,"2026-1213",now)
        self.assertEqual(handed_off["handoff"]["status"],"handed_off")
        self.assertEqual(handed_off["result"]["qa_status"],"PARTIAL")


if __name__ == "__main__":
    unittest.main()
