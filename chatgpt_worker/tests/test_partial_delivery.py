from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from chatgpt_worker.scripts.build_evidence_artifact import (
    DELIVERY_SAFETY_CHECKS,
    EvidenceError,
    _validate_qa,
    prepare_utf8_blob_payload,
    verify_utf8_blob_readback,
)


SLOTS = {
    "forty": ("Forty", "candidate-forty.html"),
    "landed": ("Landed", "candidate-landed.html"),
    "story": ("Story", "candidate-story.html"),
}


def make_report(root: Path, status: str = "PARTIAL") -> dict:
    records = []
    for slot, (template, filename) in SLOTS.items():
        payload = (
            f"<!doctype html><html lang='en'><head><title>{template}</title></head>"
            f"<body><main><h1>{template}</h1></main></body></html>"
        ).encode()
        (root / filename).write_bytes(payload)
        records.append({
            "slot_id": slot,
            "template": template,
            "filename": filename,
            "delivery_status": "VERIFIED",
            "delivery_checks": [
                {"name": name, "status": "PASS", "finding": "Verified for delivery."}
                for name in sorted(DELIVERY_SAFETY_CHECKS)
            ],
            "status": "PARTIAL" if status == "PARTIAL" else "PASS",
            "static_check_status": "PARTIAL" if status == "PARTIAL" else "PASS",
            "failures": ["Visual review incomplete."] if status == "PARTIAL" else [],
            "static_errors": [],
            "quality_dimensions": {
                name: {"status": "PASS" if status == "PASS" else "PARTIAL", "evidence": "Fixture assessment."}
                for name in ("functional", "visual", "experience")
            },
            "byte_count": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "viewports": [
                {"name": "desktop", "status": "PASS", "errors": []},
                {"name": "mobile", "status": "BLOCKED", "errors": ["Browser unavailable."]},
            ] if status == "PARTIAL" else [
                {"name": name, "status": "PASS", "errors": []}
                for name in ("desktop", "tablet", "mobile")
            ],
            "checks": [
                {"name": "exact_saved_bytes_and_static_requirements", "status": "PASS"},
                {"name": "browser_viewport_and_interaction_matrix",
                 "status": "BLOCKED" if status == "PARTIAL" else "PASS"},
                {"name": "rendered_template_credits_absent", "status": "PASS"},
            ],
        })
    return {
        "schema_version": 1,
        "run_id": "fixture-run",
        "created_at": "2026-12-13T00:00:00Z",
        "runtime_profile": "chatgpt_native",
        "finished_checks": True,
        "job_id": "00000000-0000-4000-8000-000000000001",
        "lock_id": "00000000-0000-4000-8000-000000000002",
        "source_url": "https://example.test",
        "delivery_status": "VERIFIED",
        "native_qa_status": status,
        "improvement_log": ([{
            "candidate_slot": slot,
            "category": "browser_qa",
            "severity": "medium",
            "status": "BLOCKED",
            "check": "browser_viewport_and_interaction_matrix",
            "finding": "Mobile browser review was unavailable.",
            "recommended_adjustment": "Restore browser QA availability and rerun the mobile interaction checks."
        } for slot in SLOTS] if status == "PARTIAL" else []),
        "candidate_results": records,
    }


class Utf8BlobPayloadTests(unittest.TestCase):
    def test_utf8_payload_preserves_unicode_and_six_improvement_entries(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "native-qa.json"
            report = {
                "native_qa_status": "PARTIAL",
                "improvement_log": [
                    {
                        "candidate_slot": slot,
                        "category": "content",
                        "severity": "medium",
                        "status": "BLOCKED",
                        "check": check_name,
                        "finding": f"Reviewed café, naïve copy, and “smart quotes” for {slot} ({check_name}).",
                        "recommended_adjustment": "Retain the verified UTF-8 wording — do not normalize or replace characters.",
                    }
                    for slot in SLOTS
                    for check_name in ("copy_tone", "typography")
                ],
            }
            expected_bytes = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            path.write_bytes(expected_bytes)
            content, metadata = prepare_utf8_blob_payload(path)
            self.assertEqual(content, expected_bytes.decode("utf-8"))
            self.assertEqual(content.encode("utf-8"), expected_bytes)
            self.assertEqual(metadata["byte_count"], len(expected_bytes))
            self.assertEqual(metadata["character_count"], len(content))
            self.assertNotEqual(metadata["character_count"], metadata["byte_count"])
            self.assertEqual(metadata["sha256"], hashlib.sha256(expected_bytes).hexdigest())
            self.assertEqual(metadata["encoding"], "utf-8")
            expected_git_sha = hashlib.sha1(b"blob " + str(len(expected_bytes)).encode("ascii") + bytes([0]) + expected_bytes).hexdigest()
            self.assertEqual(metadata["expected_git_blob_sha"], expected_git_sha)
            self.assertEqual(len(report["improvement_log"]), 6)
            readback = verify_utf8_blob_readback(content, expected_bytes)
            self.assertTrue(readback["verified"])
            self.assertEqual(readback["byte_count"], len(expected_bytes))
            self.assertEqual(readback["sha256"], hashlib.sha256(expected_bytes).hexdigest())

    def test_utf8_blob_readback_rejects_changed_text(self):
        with self.assertRaises(EvidenceError):
            verify_utf8_blob_readback("different", "original café".encode("utf-8"))

    def test_utf8_payload_rejects_invalid_bytes_without_replacement(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "native-qa.json"
            path.write_bytes(b'{"finding":"invalid "}' + bytes([0xff]))
            with self.assertRaises(EvidenceError):
                prepare_utf8_blob_payload(path)


class PartialEvidenceValidationTests(unittest.TestCase):
    def test_partial_report_passes_delivery_gate_with_incomplete_quality_qa(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = make_report(root, "PARTIAL")
            _validate_qa(report, report["job_id"], report["lock_id"],
                         "https://example.test/", root)

    def test_complete_pass_report_is_accepted(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = make_report(root, "PASS")
            _validate_qa(report, report["job_id"], report["lock_id"],
                         "https://example.test/", root)

    def test_report_rejects_non_deliverable_blocked_status(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = make_report(root, "PARTIAL")
            report["native_qa_status"] = "BLOCKED"
            with self.assertRaises(EvidenceError):
                _validate_qa(report, report["job_id"], report["lock_id"],
                             "https://example.test/", root)

    def test_partial_report_rejects_missing_improvement_log(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = make_report(root, "PARTIAL")
            report["improvement_log"] = []
            with self.assertRaises(EvidenceError):
                _validate_qa(report, report["job_id"], report["lock_id"],
                             "https://example.test/", root)

    def test_partial_report_rejects_candidate_shortcoming_without_log_entry(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = make_report(root, "PARTIAL")
            report["improvement_log"] = [
                item for item in report["improvement_log"]
                if item["candidate_slot"] != "story"
            ]
            with self.assertRaises(EvidenceError):
                _validate_qa(report, report["job_id"], report["lock_id"],
                             "https://example.test/", root)

    def test_every_failed_check_requires_its_own_improvement_entry(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = make_report(root, "PARTIAL")
            report["candidate_results"][0]["checks"].append({
                "name": "color_contrast", "status": "FAIL"
            })
            with self.assertRaisesRegex(EvidenceError, "color_contrast"):
                _validate_qa(report, report["job_id"], report["lock_id"],
                             "https://example.test/", root)

    def test_failed_check_passes_when_its_own_improvement_entry_is_present(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = make_report(root, "PARTIAL")
            report["candidate_results"][0]["checks"].append({
                "name": "color_contrast", "status": "FAIL"
            })
            report["improvement_log"].append({
                "candidate_slot": "forty",
                "category": "visual",
                "severity": "medium",
                "status": "FAIL",
                "check": "color_contrast",
                "finding": "Color contrast is below the required threshold.",
                "recommended_adjustment": "Adjust foreground and background colors and retest contrast.",
            })
            _validate_qa(report, report["job_id"], report["lock_id"],
                         "https://example.test/", root)

    def test_partial_report_rejects_missing_delivery_safety_check(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = make_report(root, "PARTIAL")
            report["candidate_results"][0]["delivery_checks"] = [
                check for check in report["candidate_results"][0]["delivery_checks"]
                if check["name"] != "core_contact_actions_safe"
            ]
            with self.assertRaises(EvidenceError):
                _validate_qa(report, report["job_id"], report["lock_id"],
                             "https://example.test/", root)

    def test_partial_report_rejects_candidate_digest_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = make_report(root, "PARTIAL")
            report["candidate_results"][1]["sha256"] = "0" * 64
            with self.assertRaises(EvidenceError):
                _validate_qa(report, report["job_id"], report["lock_id"],
                             "https://example.test/", root)

    def test_pass_still_requires_all_viewports_and_required_quality_checks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = make_report(root, "PASS")
            report["candidate_results"][0]["viewports"] = [
                {"name": "desktop", "status": "PASS", "errors": []}
            ]
            with self.assertRaises(EvidenceError):
                _validate_qa(report, report["job_id"], report["lock_id"],
                             "https://example.test/", root)




class RequiredFailureModeTests(unittest.TestCase):
    JOB_ID = "00000000-0000-4000-8000-000000000001"
    LOCK_ID = "00000000-0000-4000-8000-000000000002"

    def test_malformed_report_rejects_duplicate_json_keys(self):
        from chatgpt_worker.scripts.build_evidence_artifact import _read_json
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "native-qa.json"
            path.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
            with self.assertRaises(EvidenceError):
                _read_json(path, "worker native-qa.json")

    def test_missing_candidate_blocks_report_validation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = make_report(root, "PARTIAL")
            (root / "candidate-story.html").unlink()
            with self.assertRaises(EvidenceError):
                _validate_qa(report, report["job_id"], report["lock_id"],
                             "https://example.test/", root)

    def test_expired_live_lock_is_rejected_before_publication(self):
        from datetime import datetime, timezone
        from chatgpt_worker.scripts.build_evidence_artifact import _live_context
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            inbox = root / "private_automation/queue/generation/current-todo"
            jobs = root / "private_automation/queue/generation/jobs"
            inbox.mkdir(parents=True)
            jobs.mkdir(parents=True)
            (inbox / "assignment.json").write_text(json.dumps({
                "status": "assigned", "job_id": self.JOB_ID
            }), encoding="utf-8")
            (inbox / "in-progress.json").write_text(json.dumps({
                "job_id": self.JOB_ID, "lock_id": self.LOCK_ID,
                "expires_at_utc": "2026-12-12T00:00:00Z"
            }), encoding="utf-8")
            (jobs / f"{self.JOB_ID}.json").write_text(json.dumps({
                "job_id": self.JOB_ID, "status": "assigned",
                "row": {"website": "https://example.test"}
            }), encoding="utf-8")
            with self.assertRaisesRegex(EvidenceError, "expired"):
                _live_context(root, self.JOB_ID, self.LOCK_ID,
                              now=datetime(2026, 12, 13, tzinfo=timezone.utc))

    def test_interrupted_blob_preparation_is_resumable_without_rewriting_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidate-forty.html"
            original = "<!doctype html><html><body>café</body></html>\n".encode("utf-8")
            path.write_bytes(original)
            first_content, first_meta = prepare_utf8_blob_payload(path)
            # Simulate interruption after blob creation but before tree/commit.
            # A resumed worker reuses the same saved bytes and deterministic Git object ID.
            second_content, second_meta = prepare_utf8_blob_payload(path)
            self.assertEqual(second_content, first_content)
            self.assertEqual(second_meta, first_meta)
            self.assertEqual(path.read_bytes(), original)
            self.assertTrue(verify_utf8_blob_readback(second_content, original)["verified"])


if __name__ == "__main__":
    unittest.main()
