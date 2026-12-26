"""Regression tests for strict root/www hostname equivalence."""
import unittest

from chatgpt_worker.scripts.build_evidence_artifact import _same_business_host


class WebsiteHostEquivalenceTests(unittest.TestCase):
    def test_root_and_www_are_equivalent(self):
        self.assertTrue(_same_business_host("https://kleisconstruction.com/", "https://www.kleisconstruction.com/"))
        self.assertTrue(_same_business_host("https://WWW.KLEISCONSTRUCTION.COM./", "https://kleisconstruction.com/"))

    def test_unrelated_subdomains_are_not_equivalent(self):
        self.assertFalse(_same_business_host("https://shop.kleisconstruction.com/", "https://kleisconstruction.com/"))
        self.assertFalse(_same_business_host("https://notkleisconstruction.com/", "https://kleisconstruction.com/"))

    def test_invalid_or_missing_urls_are_not_equivalent(self):
        self.assertFalse(_same_business_host("not-a-url", "https://kleisconstruction.com/"))
        self.assertFalse(_same_business_host(None, "https://kleisconstruction.com/"))


if __name__ == "__main__":
    unittest.main()
