"""Fail-closed JSON Schema regression tests for Phase 1 worker lifecycle logs."""
import copy
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

SCHEMA = Path(__file__).resolve().parents[1] / "skills" / "website-poc-generator" / "references" / "worker-execution-log.schema.json"
SCHEMA = (Path(__file__).resolve().parents[1] / "skills/website-poc-generator/references/worker-execution-log.schema.json")
def valid_record():
    repo = "hometownredesign/git-content-private"
    branch = "chatgpt-worker"
    documents = {"commit":"c"*40,"documents":[{"path":"SKILL.md","blob_sha":"d"*40}]}
    event = {"event_id":"11111111-1111-4111-8111-111111111111","occurred_at_utc":"2027-01-01T19:00:00Z","event_type":"INVOCATION_STARTED","stage":"invocation_started","outcome":"SUCCESS","details":"Initial lifecycle log committed and read back.","operation":"commit_initial_lifecycle_log","attempt_number":1,"repository":repo,"branch":branch,"pinned_documentation_revisions":"top-level:pinned_documentation_revisions","api_route":"Git Data API commit/readback","api_response":{"class":"SUCCESS","status_code":None,"request_id":None,"message":"Commit and exact readback verified."},"commit_shas":[{"repository":repo,"sha":"a"*40,"path":"worker-logs/test.json"}],"blob_shas":[{"repository":repo,"sha":"b"*40,"path":"worker-logs/test.json"}],"recovery":None,"last_verified_state":"Initial log readback verified; assignment not yet inspected."}
    base = {"schema_version":1,"invocation_id":"22222222-2222-4222-8222-222222222222","worker_id":"33333333-3333-4333-8333-333333333333","worker_display_name":None,"started_at_utc":"2027-01-01T19:00:00Z","updated_at_utc":"2027-01-01T19:00:00Z","current_status":"STARTED","current_stage":"documentation_verified","repository":repo,"branch":branch,"pinned_documentation_revisions":{"public":documents,"private":documents},"events":[event]}
    base.update({"job_id":None,"customer_key":None,"customer_name":None,"lock_id":None})
    return base

class WorkerExecutionLogSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def assert_invalid(self, record):
        self.assertTrue(list(self.validator.iter_errors(record)))

    def test_complete_record_is_valid(self):
        self.assertEqual(list(self.validator.iter_errors(valid_record())), [])

    def test_rejects_missing_top_level_field(self):
        record = valid_record(); del record["repository"]; self.assert_invalid(record)

    def test_rejects_missing_event_field(self):
        record = valid_record(); del record["events"][0]["operation"]; self.assert_invalid(record)

    def test_rejects_invalid_outcome(self):
        record = valid_record(); record["events"][0]["outcome"] = "MAYBE"; self.assert_invalid(record)

    def test_rejects_invalid_response_class(self):
        record = valid_record(); record["events"][0]["api_response"]["class"] = "OKAY"; self.assert_invalid(record)

    def test_rejects_bad_timestamp(self):
        record = valid_record(); record["events"][0]["occurred_at_utc"] = "yesterday"; self.assert_invalid(record)

    def test_rejects_non_positive_attempt(self):
        record = valid_record(); record["events"][0]["attempt_number"] = 0; self.assert_invalid(record)

    def test_rejects_malformed_commit_sha(self):
        record = valid_record(); record["events"][0]["commit_shas"][0]["sha"] = "abc"; self.assert_invalid(record)

    def test_rejects_missing_explicit_null(self):
        record = valid_record(); del record["events"][0]["recovery"]; self.assert_invalid(record)

    def test_rejects_wrong_repository_or_branch(self):
        record = valid_record(); record["branch"] = "other"; self.assert_invalid(record)


    def test_rejects_malformed_blob_sha(self):
        record = valid_record(); record["events"][0]["blob_shas"][0]["sha"] = "xyz"; self.assert_invalid(record)

    def test_rejects_missing_event_branch(self):
        record = valid_record(); del record["events"][0]["branch"]; self.assert_invalid(record)

    def test_rejects_empty_event_repository(self):
        record = valid_record(); record["events"][0]["repository"] = ""; self.assert_invalid(record)

if __name__ == "__main__":
    unittest.main()
