"""Regression tests for worker QA compatibility and canonical slot validation."""

from __future__ import annotations

import unittest

from chatgpt_worker.qa_compat import normalize_current_report, validate_worker_report_created_at
from chatgpt_worker.scripts.build_evidence_artifact import (
    EvidenceError,
    _validate_candidate_assignment,
    _validate_runtime_profile,
)


class QACompatibilityTests(unittest.TestCase):

    def test_worker_report_created_at_requires_nonempty_timezone_aware_iso8601(self) -> None:
        for invalid in (
            {},
            {"created_at": None},
            {"created_at": ""},
            {"created_at": "   "},
            {"created_at": "2026-12-18T01:50:03"},
            {"created_at": "not-a-date"},
            {"created_at_utc": "2026-12-18T01:50:03Z"},
        ):
            with self.subTest(report=invalid):
                with self.assertRaisesRegex(ValueError, "created_at"):
                    validate_worker_report_created_at(invalid)

        for valid in (
            "2026-12-18T01:50:03Z",
            "2026-12-18T01:50:03.857343+00:00",
            "2026-12-17T20:50:03-05:00",
        ):
            with self.subTest(created_at=valid):
                self.assertEqual(
                    validate_worker_report_created_at({"created_at": valid}),
                    valid,
                )

    def _normalize(self, slot: str, template: object, filename: str) -> dict[str, object]:
        record: dict[str, object] = {
            "slot_id": slot,
            "template": template,
            "filename": filename,
        }
        normalize_current_report({"candidates": [record]})
        return record

    def test_all_worker_slot_labels_and_template_metadata_objects_normalize(self) -> None:
        expected = {
            "Forty": ("forty", "Forty", "candidate-forty.html"),
            "Landed": ("landed", "Landed", "candidate-landed.html"),
            "Story": ("story", "Story", "candidate-story.html"),
        }
        for label, (slot, template_name, filename) in expected.items():
            with self.subTest(slot=label):
                record = self._normalize(
                    label,
                    {
                        "name": template_name,
                        "signature_id": f"signature-{slot}",
                        "reference_url": "https://example.com/reference",
                    },
                    filename,
                )
                self.assertEqual(record["slot_id"], slot)
                self.assertEqual(record["template"], template_name)
                _validate_candidate_assignment(record, slot)

    def test_canonical_template_strings_are_preserved(self) -> None:
        for slot, template, filename in (
            ("forty", "Forty", "candidate-forty.html"),
            ("landed", "Landed", "candidate-landed.html"),
            ("story", "Story", "candidate-story.html"),
        ):
            with self.subTest(slot=slot):
                record = self._normalize(slot, template, filename)
                self.assertEqual(record["template"], template)
                _validate_candidate_assignment(record, slot)

    def test_wrong_template_name_is_not_rewritten_or_accepted(self) -> None:
        record = self._normalize(
            "Forty",
            {"name": "Landed", "signature_id": "wrong-slot"},
            "candidate-forty.html",
        )
        self.assertEqual(record["template"], "Landed")
        with self.assertRaisesRegex(EvidenceError, "template/filename"):
            _validate_candidate_assignment(record, "forty")

    def test_missing_template_name_is_not_silently_accepted(self) -> None:
        record = self._normalize(
            "Forty",
            {"signature_id": "missing-name"},
            "candidate-forty.html",
        )
        self.assertIsInstance(record["template"], dict)
        with self.assertRaisesRegex(EvidenceError, "template/filename"):
            _validate_candidate_assignment(record, "forty")

    def test_wrong_filename_is_rejected(self) -> None:
        record = self._normalize("Forty", "Forty", "candidate-landed.html")
        with self.assertRaisesRegex(EvidenceError, "template/filename"):
            _validate_candidate_assignment(record, "forty")

    def test_runtime_profile_allowlist_is_exact(self) -> None:
        for profile in ("chatgpt_native", "browser_github_limited"):
            with self.subTest(profile=profile):
                self.assertEqual(
                    _validate_runtime_profile({"runtime_profile": profile}),
                    profile,
                )
        for profile in ("full_parity", "unknown", "", None):
            with self.subTest(profile=profile):
                with self.assertRaisesRegex(EvidenceError, "runtime_profile"):
                    _validate_runtime_profile({"runtime_profile": profile})


if __name__ == "__main__":
    unittest.main()
