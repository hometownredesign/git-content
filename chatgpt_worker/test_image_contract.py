from __future__ import annotations

import json
import unittest

from chatgpt_worker.scripts.build_evidence_artifact import (
    EvidenceError,
    _inspect_candidate_image_contract,
    _repair_candidate_image_alt_text,
    _repair_candidate_image_attribution,
    _validate_candidate_image_set,
)


def candidate(slot: str, ids: list[str], hero: str) -> dict[str, object]:
    entries = []
    tags = []
    for image_id in ids:
        url = f"https://images.pexels.com/photos/{image_id}/photo.jpg?auto=compress&w=1400"
        entries.append({
            "image_id": image_id,
            "url": url,
            "section": "hero" if image_id == hero else "gallery",
            "source_type": "pexels",
            "source_page": "https://www.pexels.com/",
            "photo_page": f"https://www.pexels.com/photo/{image_id}/",
            "creator": "Photographer credited on photo page",
            "terms_url": "https://www.pexels.com/license/",
            "license_summary": "Commercial-use terms reviewed",
            "rights_basis": "Pexels license reviewed",
            "attribution_required": True,
            "attribution_text": "Photo by Photographer credited on photo page on Pexels",
            "alt": "Relevant business-category photograph",
        })
        role = ' data-image-role="hero"' if image_id == hero else ""
        tags.append(
            f'<img data-image-id="{image_id}"{role} src="{url}" alt="Relevant photograph">'
        )
    ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
    source = (
        f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} -->'
        f'<html><head></head><body>{"".join(tags)}</body></html>'
    )
    return _inspect_candidate_image_contract(source, slot)


def inspect_entries(entries: list[dict[str, object]], hero: str, website_url: str | None = None):
    tags = []
    for entry in entries:
        role = ' data-image-role="hero"' if entry["image_id"] == hero else ""
        tags.append(
            f'<img data-image-id="{entry["image_id"]}"{role} src="{entry["url"]}" alt="Relevant photograph">'
        )
    ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
    source = f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} --><html><body>{"".join(tags)}</body></html>'
    return _inspect_candidate_image_contract(source, "forty", website_url)


class CandidateImageContractTests(unittest.TestCase):
    def test_two_candidates_pass_with_unique_heroes_and_three_exclusive_photos(self):
        _validate_candidate_image_set({
            "forty": candidate("forty", ["a1", "a2", "a3", "s1", "s2", "s3"], "a1"),
            "story": candidate("story", ["b1", "b2", "b3", "s1", "s2", "s3"], "b1"),
        })

    def test_duplicate_hero_is_rejected(self):
        with self.assertRaisesRegex(EvidenceError, "different hero"):
            _validate_candidate_image_set({
                "forty": candidate("forty", ["a1", "a2", "a3", "s1", "s2", "s3"], "a1"),
                "story": candidate("story", ["a1", "b2", "b3", "s1", "s2", "s3"], "a1"),
            })

    def test_fewer_than_three_exclusive_photos_is_rejected(self):
        with self.assertRaisesRegex(EvidenceError, "candidate-exclusive"):
            _validate_candidate_image_set({
                "forty": candidate("forty", ["a1", "a2", "a3", "s1", "s2", "s3"], "a1"),
                "story": candidate("story", ["a1", "a2", "a3", "s1", "s2", "b1"], "b1"),
            })

    def test_missing_terms_url_does_not_fail_when_photo_page_and_attribution_present(self):
        item = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = item["entries"]
        entries[1]["terms_url"] = ""
        entries[1]["attribution_text"] = "Photo by Photographer credited on photo page on Pexels"
        tags = []
        for entry in entries:
            role = ' data-image-role="hero"' if entry["image_id"] == "a1" else ""
            tags.append(
                f'<img data-image-id="{entry["image_id"]}"{role} src="{entry["url"]}" alt="Relevant photograph">'
            )
        ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
        source = f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} --><html><body>{"".join(tags)}</body></html>'
        # Third-party stock needs provider credit, not separate license paperwork.
        inspected = _inspect_candidate_image_contract(source, "forty")
        self.assertEqual(inspected["entries"][1]["source_type"], "pexels")


    def test_missing_source_type_is_inferred_from_provider_asset_host_and_warned(self):
        original = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = [dict(item) for item in original["entries"]]
        entries[0].pop("source_type")
        inspected = inspect_entries(entries, "a1")
        first = next(item for item in inspected["entries"] if item["image_id"] == "a1")
        self.assertEqual(first["source_type"], "pexels")
        self.assertEqual(first["source_type_status"], "inferred")
        self.assertIn("source_type_inferred_from_provider_url", first["warnings"])

    def test_unidentifiable_source_type_is_unknown_warning_not_failure(self):
        entries = []
        for index in range(6):
            image_id = f"u{index}"
            url = f"https://cdn.example.test/photos/{image_id}.jpg"
            entries.append({
                "image_id": image_id, "url": url, "section": "gallery",
                "source_page": "https://example.test/gallery", "creator": "Unknown",
                "rights_basis": "Rights reviewed by operator", "alt": "Relevant photograph",
                "photo_page": "https://example.test/photo", "terms_url": "https://example.test/terms",
                "license_summary": "Terms reviewed",
            })
        inspected = inspect_entries(entries, "u0")
        first = next(item for item in inspected["entries"] if item["image_id"] == "u0")
        self.assertEqual(first["source_type"], "unknown")
        self.assertEqual(first["source_type_status"], "unknown")
        self.assertIn("source_type_unverified", first["warnings"])

    def test_missing_source_page_is_warning_when_stock_creator_is_credited(self):
        original = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = [dict(item) for item in original["entries"]]
        entries[0]["source_page"] = ""
        inspected = inspect_entries(entries, "a1")
        first = next(item for item in inspected["entries"] if item["image_id"] == "a1")
        self.assertIn("missing_source_page", first["warnings"])

    def test_conflicting_provider_source_type_remains_a_hard_failure(self):
        original = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = [dict(item) for item in original["entries"]]
        entries[0]["source_type"] = "unsplash"
        with self.assertRaisesRegex(EvidenceError, "conflicts with provider-owned URL evidence"):
            inspect_entries(entries, "a1")

    def test_stock_image_requires_provider_level_rights_basis(self):
        original = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = [dict(item) for item in original["entries"]]
        entries[0].pop("rights_basis", None)
        with self.assertRaisesRegex(EvidenceError, "missing required rights_basis"):
            inspect_entries(entries, "a1")

    def test_fewer_than_six_images_is_rejected(self):
        with self.assertRaisesRegex(EvidenceError, "exactly six"):
            candidate("forty", ["a1", "a2", "a3", "a4", "a5"], "a1")

    def test_more_than_six_images_is_rejected(self):
        with self.assertRaisesRegex(EvidenceError, "exactly six"):
            candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6", "a7"], "a1")

    def test_html_image_without_ledger_entry_is_rejected(self):
        original = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = original["entries"]
        tags = []
        for entry in entries:
            role = ' data-image-role="hero"' if entry["image_id"] == "a1" else ""
            tags.append(
                f'<img data-image-id="{entry["image_id"]}"{role} '
                f'src="{entry["url"]}" alt="Relevant photograph">'
            )
        tags.append('<img data-image-id="untracked" src="https://cdn.example.test/untracked.jpg" alt="Untracked">')
        ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
        source = f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} --><html><body>{"".join(tags)}</body></html>'
        with self.assertRaisesRegex(EvidenceError, "no matching image-ledger entry"):
            _inspect_candidate_image_contract(source, "forty")

    def test_html_image_without_stable_id_is_rejected(self):
        original = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = original["entries"]
        tags = []
        for entry in entries:
            role = ' data-image-role="hero"' if entry["image_id"] == "a1" else ""
            tags.append(
                f'<img data-image-id="{entry["image_id"]}"{role} '
                f'src="{entry["url"]}" alt="Relevant photograph">'
            )
        tags.append('<img src="https://cdn.example.test/untracked.jpg" alt="Untracked">')
        ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
        source = f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} --><html><body>{"".join(tags)}</body></html>'
        with self.assertRaisesRegex(EvidenceError, "without data-image-id"):
            _inspect_candidate_image_contract(source, "forty")


    def test_missing_ledger_alt_is_repaired_from_existing_rendered_alt(self):
        original = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = [dict(item) for item in original["entries"]]
        entries[0].pop("alt")
        tags = []
        for entry in entries:
            role = ' data-image-role="hero"' if entry["image_id"] == "a1" else ""
            tags.append(
                f'<img data-image-id="{entry["image_id"]}"{role} src="{entry["url"]}" alt="Existing descriptive text">'
            )
        ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
        source = f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} --><html><body>{"".join(tags)}</body></html>'
        repaired, changes = _repair_candidate_image_alt_text(source, "forty")
        self.assertEqual(len(changes), 1)
        self.assertIn('"alt":"Existing descriptive text"', repaired)
        inspected = _inspect_candidate_image_contract(repaired, "forty")
        first = next(item for item in inspected["entries"] if item["image_id"] == "a1")
        self.assertEqual(first["alt"], "Existing descriptive text")

    def test_missing_rendered_alt_is_repaired_from_existing_ledger_alt(self):
        original = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = [dict(item) for item in original["entries"]]
        tags = []
        for entry in entries:
            role = ' data-image-role="hero"' if entry["image_id"] == "a1" else ""
            alt = "" if entry["image_id"] == "a1" else ' alt="Relevant photograph"'
            tags.append(
                f'<img data-image-id="{entry["image_id"]}"{role} src="{entry["url"]}"{alt}>'
            )
        ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
        source = f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} --><html><body>{"".join(tags)}</body></html>'
        repaired, changes = _repair_candidate_image_alt_text(source, "forty")
        self.assertEqual(len(changes), 1)
        self.assertRegex(repaired, r'data-image-id="a1"[^>]*alt="Relevant business-category photograph"')
        _inspect_candidate_image_contract(repaired, "forty")

    def test_missing_alt_without_trustworthy_source_is_not_fabricated(self):
        original = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = [dict(item) for item in original["entries"]]
        entries[0].pop("alt")
        tags = []
        for entry in entries:
            role = ' data-image-role="hero"' if entry["image_id"] == "a1" else ""
            alt = "" if entry["image_id"] == "a1" else ' alt="Relevant photograph"'
            tags.append(
                f'<img data-image-id="{entry["image_id"]}"{role} src="{entry["url"]}"{alt}>'
            )
        ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
        source = f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} --><html><body>{"".join(tags)}</body></html>'
        with self.assertRaisesRegex(EvidenceError, "no trustworthy alt source"):
            _repair_candidate_image_alt_text(source, "forty")

    def test_explicitly_decorative_image_gets_empty_alt(self):
        original = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = [dict(item) for item in original["entries"]]
        entries[0].pop("alt")
        tags = []
        for entry in entries:
            role = ' data-image-role="hero"' if entry["image_id"] == "a1" else ""
            decorative = ' data-decorative="true"' if entry["image_id"] == "a1" else ""
            alt = "" if entry["image_id"] == "a1" else ' alt="Relevant photograph"'
            tags.append(
                f'<img data-image-id="{entry["image_id"]}"{role}{decorative} src="{entry["url"]}"{alt}>'
            )
        ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
        source = f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} --><html><body>{"".join(tags)}</body></html>'
        repaired, changes = _repair_candidate_image_alt_text(source, "forty")
        self.assertEqual(changes[0]["action"], "decorative_empty_alt")
        inspected = _inspect_candidate_image_contract(repaired, "forty")
        first = next(item for item in inspected["entries"] if item["image_id"] == "a1")
        self.assertEqual(first["alt"], "")
        self.assertTrue(first["decorative"])
        self.assertRegex(repaired, r'data-image-id="a1"[^>]*alt=""')

    def test_first_party_business_domain_images_need_no_stock_license_paperwork_or_attribution(self):
        entries = []
        for index in range(6):
            image_id = f"owned{index}"
            entries.append({
                "image_id": image_id,
                "url": f"https://www.example.test/images/{image_id}.jpg",
                "section": "hero" if index == 0 else "gallery",
                "source_type": "business_source",
                "source_page": "https://www.example.test/",
                "rights_basis": "Source-site image used for the same business redesign under project policy",
                "alt": "Business-owned photograph",
            })
        inspected = inspect_entries(entries, "owned0", "https://example.test/")
        self.assertTrue(all(item["source_type"] == "business_source" for item in inspected["entries"]))
        self.assertTrue(all(not item["warnings"] for item in inspected["entries"]))

    def test_stock_image_on_business_source_page_requires_provider_credit_and_provenance(self):
        entries = []
        for index in range(6):
            image_id = f"stock{index}"
            entries.append({
                "image_id": image_id,
                "url": f"https://images.pexels.com/photos/{image_id}/photo.jpg",
                "section": "hero" if index == 0 else "gallery",
                "source_page": "https://www.example.test/gallery/",
                "photo_page": f"https://www.pexels.com/photo/{image_id}/",
                "rights_basis": "Pexels standard platform license accepted by project policy",
                "attribution_required": True,
                "creator": "Photographer Name",
                "attribution_text": "Photo by Photographer Name on Pexels",
                "alt": "Stock photograph used on business source page",
            })
        inspected = inspect_entries(entries, "stock0", "https://example.test/")
        self.assertTrue(all(item["source_type"] == "pexels" for item in inspected["entries"]))

    def test_stock_image_without_provider_credit_is_rejected(self):
        entries = []
        for index in range(6):
            image_id = f"nocredit{index}"
            entries.append({
                "image_id": image_id,
                "url": f"https://images.pexels.com/photos/{image_id}/photo.jpg",
                "section": "hero" if index == 0 else "gallery",
                "source_page": "https://www.example.test/gallery/",
                "photo_page": f"https://www.pexels.com/photo/{image_id}/",
                "rights_basis": "Pexels standard platform license accepted by project policy",
                "attribution_required": True,
                "creator": "Photographer Name",
                "alt": "Stock photograph",
            })
        with self.assertRaisesRegex(EvidenceError, "attribution_text"):
            inspect_entries(entries, "nocredit0", "https://example.test/")

    def test_first_party_business_domain_cannot_override_stock_asset_host(self):
        entries = []
        for index in range(6):
            image_id = f"pexels{index}"
            entries.append({
                "image_id": image_id,
                "url": f"https://images.pexels.com/photos/{image_id}/photo.jpg",
                "section": "hero" if index == 0 else "gallery",
                "source_page": "https://www.example.test/",
                "photo_page": f"https://www.pexels.com/photo/{image_id}/",
                "rights_basis": "Pexels standard platform license accepted by project policy",
                "attribution_required": True,
                "creator": "Photographer Name",
                "attribution_text": "Photo by Photographer Name on Pexels",
                "alt": "Stock photograph",
            })
        inspected = inspect_entries(entries, "pexels0", "https://example.test/")
        self.assertEqual(inspected["entries"][0]["source_type"], "pexels")

    def test_stock_image_proxied_through_business_domain_keeps_third_party_credit(self):
        entries = []
        for index in range(6):
            image_id = f"proxied{index}"
            entries.append({
                "image_id": image_id,
                "url": f"https://www.example.test/cdn/{image_id}.jpg",
                "source_type": "pexels",
                "section": "hero" if index == 0 else "gallery",
                "source_page": "https://www.example.test/gallery/",
                "photo_page": f"https://www.pexels.com/photo/{image_id}/",
                "rights_basis": "Pexels standard platform license accepted by project policy",
                "attribution_required": True,
                "creator": "Photographer Name",
                "attribution_text": "Photo by Photographer Name on Pexels",
                "alt": "Stock photograph proxied by the business",
            })
        inspected = inspect_entries(entries, "proxied0", "https://example.test/")
        self.assertEqual(inspected["entries"][0]["source_type"], "pexels")

    def test_third_party_attribution_must_name_creator_and_provider(self):
        original = candidate("forty", ["a1", "a2", "a3", "a4", "a5", "a6"], "a1")
        entries = [dict(item) for item in original["entries"]]
        entries[0]["attribution_text"] = "Pexels stock image"
        with self.assertRaisesRegex(EvidenceError, "both"):
            inspect_entries(entries, "a1")

    def test_stock_image_without_required_attribution_does_not_get_invented_credit(self):
        entries = []
        tags = []
        for index in range(6):
            image_id = f"nocredit{index}"
            url = f"https://images.pexels.com/photos/{image_id}/photo.jpg"
            entries.append({
                "image_id": image_id, "url": url,
                "section": "hero" if index == 0 else "gallery",
                "source_page": "https://www.example.test/gallery/",
                "photo_page": f"https://www.pexels.com/photo/{image_id}/",
                "rights_basis": "Pexels standard platform license accepted by project policy",
                "attribution_required": False,
                "creator": "not credited on source page",
                "alt": "Stock photograph",
            })
            role = ' data-image-role="hero"' if index == 0 else ""
            tags.append(f'<img data-image-id="{image_id}"{role} src="{url}" alt="Stock photograph">')
        ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
        source = f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} --><html><body>{"".join(tags)}</body></html>'
        repaired, changes = _repair_candidate_image_attribution(source, "forty")
        self.assertEqual(changes, [])
        self.assertEqual(repaired, source)
        inspected = _inspect_candidate_image_contract(repaired, "forty")
        self.assertFalse(inspected["entries"][0]["attribution_required"])

    def test_missing_stock_attribution_is_generated_from_verified_creator(self):
        entries = []
        tags = []
        for index in range(6):
            image_id = f"credit{index}"
            url = f"https://images.pexels.com/photos/{image_id}/photo.jpg"
            entries.append({
                "image_id": image_id, "url": url,
                "section": "hero" if index == 0 else "gallery",
                "photo_page": f"https://www.pexels.com/photo/{image_id}/",
                "rights_basis": "Pexels standard platform license accepted by project policy",
                "attribution_required": True,
                "creator": "Known Photographer", "alt": "Stock photograph",
            })
            role = ' data-image-role="hero"' if index == 0 else ""
            tags.append(f'<img data-image-id="{image_id}"{role} src="{url}" alt="Stock photograph">')
        ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
        source = f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} --><html><body>{"".join(tags)}</body></html>'
        repaired, changes = _repair_candidate_image_attribution(source, "forty")
        self.assertEqual(len(changes), 6)
        self.assertIn("Photo by Known Photographer on Pexels", repaired)
        inspected = _inspect_candidate_image_contract(repaired, "forty")
        self.assertEqual(inspected["entries"][0]["attribution_text"], "Photo by Known Photographer on Pexels")

    def test_missing_stock_creator_cannot_be_automatically_credited(self):
        entries = []
        tags = []
        for index in range(6):
            image_id = f"nocreator{index}"
            url = f"https://images.pexels.com/photos/{image_id}/photo.jpg"
            entries.append({
                "image_id": image_id, "url": url,
                "section": "hero" if index == 0 else "gallery",
                "photo_page": f"https://www.pexels.com/photo/{image_id}/",
                "rights_basis": "Pexels standard platform license accepted by project policy",
                "attribution_required": True,
                "alt": "Stock photograph",
            })
            role = ' data-image-role="hero"' if index == 0 else ""
            tags.append(f'<img data-image-id="{image_id}"{role} src="{url}" alt="Stock photograph">')
        ledger = json.dumps({"version": 1, "images": entries}, separators=(",", ":"))
        source = f'<!doctype html><!-- IMAGE-ASSET-LEDGER: {ledger} --><html><body>{"".join(tags)}</body></html>'
        with self.assertRaisesRegex(EvidenceError, "no identified creator"):
            _repair_candidate_image_attribution(source, "forty")


if __name__ == "__main__":
    unittest.main()
