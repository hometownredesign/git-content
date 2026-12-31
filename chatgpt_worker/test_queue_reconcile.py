"""Regression tests for website-level generation intake idempotency."""
import unittest
from datetime import datetime, timezone
from uuid import uuid4
from chatgpt_worker.queue import QueueConflict, reconcile_sources, stable_job_id

NOW = datetime(2026, 12, 31, tzinfo=timezone.utc)

def source(website, *, retry_of=None, reason=None, job_id=None):
    item = {"provider": "chatgpt-worker", "job_id": job_id or str(uuid4()), "batch_id": str(uuid4()),
            "result_slug": "sample-business", "row": {"business": "Sample Business", "website": website}}
    if retry_of is not None:
        item.update({"retry_of_job_id": retry_of, "requeue_reason": reason})
    return item

def completed(job_id, website):
    return {"job_id": job_id, "status": "completed", "row": {"business": "Old Label", "website": website},
            "result_slug": "sample-business"}

class ReconcileDuplicateGuardTests(unittest.TestCase):
    def test_same_source_id_is_idempotent(self):
        item = source("https://www.Example.com/")
        first, _ = reconcile_sources([item], {}, NOW)
        second, stats = reconcile_sources([item], first, NOW)
        self.assertEqual(first, second)
        self.assertEqual(stats["created"], 0)

    def test_different_batch_cannot_duplicate_queued_website(self):
        first, _ = reconcile_sources([source("https://example.com")], {}, NOW)
        with self.assertRaises(QueueConflict):
            reconcile_sources([source("http://www.example.com/")], first, NOW)

    def test_retry_requires_completed_same_website_predecessor(self):
        with self.assertRaises(QueueConflict):
            reconcile_sources([source("https://example.com", retry_of=str(uuid4()), reason="refresh")], {}, NOW)

    def test_completed_predecessor_allows_one_retry_and_replay_is_safe(self):
        predecessor = str(uuid4())
        existing = {predecessor: completed(predecessor, "https://example.com")}
        first = source("https://www.example.com", retry_of=predecessor, reason="six image policy")
        updated, stats = reconcile_sources([first], existing, NOW)
        self.assertEqual(stats["created"], 1)
        replay = source("http://example.com/", retry_of=predecessor, reason="six image policy")
        repeated, replay_stats = reconcile_sources([first, replay], updated, NOW)
        self.assertEqual(repeated, updated)
        self.assertEqual(replay_stats["created"], 0)

    def test_retry_blocked_while_same_website_is_assigned(self):
        predecessor, assigned = str(uuid4()), str(uuid4())
        existing = {predecessor: completed(predecessor, "https://example.com"),
                    assigned: {"job_id": assigned, "status": "assigned", "row": {"website": "https://www.example.com"}}}
        with self.assertRaises(QueueConflict):
            reconcile_sources([source("https://example.com", retry_of=predecessor, reason="refresh")], existing, NOW)

    def test_unreconciled_duplicate_retry_rows_collapse_to_one(self):
        predecessor = str(uuid4())
        existing = {predecessor: completed(predecessor, "https://example.com")}
        a = source("https://example.com", retry_of=predecessor, reason="refresh", job_id="00000000-0000-4000-8000-000000000001")
        b = source("https://www.example.com", retry_of=predecessor, reason="refresh", job_id="00000000-0000-4000-8000-000000000002")
        updated, stats = reconcile_sources([b, a], existing, NOW)
        self.assertEqual(stats["created"], 1)
        self.assertIn(stable_job_id(a["job_id"]), updated)
        self.assertNotIn(stable_job_id(b["job_id"]), updated)

if __name__ == "__main__":
    unittest.main()
