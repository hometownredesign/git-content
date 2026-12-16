"""Compatibility normalization for published worker native-QA reports."""
from __future__ import annotations

DELIVERY_SAFETY_CHECKS = {
    "truthful_source_grounded_content",
    "safe_core_contact_actions",
    "no_unsafe_forms_or_file_uploads",
    "standalone_html_document_integrity",
}


def normalize_current_report(qa: dict[str, object]) -> None:
    """Read-only adapter for the published native-QA 1.0 report shape."""
    if qa.get("schema_version") == "1.0":
        qa["schema_version"] = 1
    if qa.get("runtime_profile") == "full_parity":
        qa["runtime_profile"] = "chatgpt_native"
    records = qa.get("candidate_results")
    if not isinstance(records, list):
        return
    all_safe = True
    slot_names = {"Forty": "forty", "Landed": "landed", "Story": "story"}
    viewport_names = {"1440x900": "desktop", "768x900": "tablet", "390x844": "mobile"}
    for record in records:
        if not isinstance(record, dict):
            all_safe = False
            continue
        if record.get("slot_id") in slot_names:
            record["slot_id"] = slot_names[record["slot_id"]]
        safety = record.get("delivery_safety")
        if not isinstance(safety, dict):
            safety = {}
        delivery_checks = []
        for name in DELIVERY_SAFETY_CHECKS:
            item = safety.get(name)
            if not isinstance(item, dict) or item.get("status") != "PASS" or not isinstance(item.get("evidence"), str) or not item["evidence"].strip():
                all_safe = False
                continue
            delivery_checks.append({"name": name, "status": "PASS", "finding": item["evidence"]})
        record["delivery_checks"] = delivery_checks
        record["delivery_status"] = "VERIFIED" if len(delivery_checks) == len(DELIVERY_SAFETY_CHECKS) else "UNVERIFIED"
        checks = record.get("checks", [])
        if isinstance(checks, list):
            for check in checks:
                if isinstance(check, dict) and "name" not in check and isinstance(check.get("id"), str):
                    check["name"] = check["id"]
        else:
            record["checks"] = []
        raw_viewports = record.get("viewports")
        if isinstance(raw_viewports, dict):
            normalized_viewports = []
            for raw_name, item in raw_viewports.items():
                if not isinstance(item, dict) or raw_name not in viewport_names:
                    continue
                entry = dict(item)
                entry["name"] = viewport_names[raw_name]
                if "errors" not in entry:
                    entry["errors"] = [] if entry.get("status") == "PASS" else ["Reported viewport did not pass"]
                normalized_viewports.append(entry)
            record["viewports"] = normalized_viewports
        record.setdefault("failures", [])
        record.setdefault("static_errors", [])
        checks_by_name = {item.get("name"): item for item in record.get("checks", []) if isinstance(item, dict)}
        static_ids = {"exact_saved_bytes_and_static_requirements", "no_file_upload_controls", "standalone_dependency_free_html"}
        static_pass = all(isinstance(checks_by_name.get(name), dict) and checks_by_name[name].get("status") == "PASS" for name in static_ids)
        record["static_check_status"] = "PASS" if static_pass else "FAIL"
        if not static_pass and not record["static_errors"]:
            record["static_errors"] = ["One or more required static delivery checks did not pass"]
        record["status"] = record.get("status", "FAIL")
    # publication_status is a pre-publication checkpoint, not delivery approval.
    # Derive VERIFIED only from all explicit per-candidate safety attestations.
    qa["delivery_status"] = "VERIFIED" if all_safe and len(records) == 3 else "UNVERIFIED"


