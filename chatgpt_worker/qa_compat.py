"""Compatibility normalization for published worker native-QA reports."""
from __future__ import annotations

DELIVERY_SAFETY_CHECKS = {
    "truthful_source_grounded_content",
    "safe_core_contact_actions",
    "no_unsafe_forms_or_file_uploads",
    "standalone_html_document_integrity",
}

SLOT_NAMES = {"Forty": "forty", "Landed": "landed", "Story": "story"}

def validate_worker_report_created_at(qa: dict[str, object]) -> str:
    """Accept either timestamp key; reject malformed or conflicting aliases.

    The verifier's canonical timestamp is created_at. created_at_utc remains a
    supported legacy/current-worker alias. When both are present, both must be
    valid timezone-aware ISO-8601 values representing the same instant.
    """
    from datetime import datetime, timezone

    fields = [field for field in ("created_at", "created_at_utc") if field in qa]
    if not fields:
        raise ValueError("native-qa.json must include created_at or created_at_utc")

    parsed_values: list[tuple[str, datetime]] = []
    for field in fields:
        value = qa.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"native-qa.json {field} must be a non-empty string")
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(
                f"native-qa.json {field} must be a timezone-aware ISO-8601 date-time"
            ) from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError(
                f"native-qa.json {field} must be a timezone-aware ISO-8601 date-time"
            )
        parsed_values.append((field, parsed.astimezone(timezone.utc)))

    if len(parsed_values) == 2 and parsed_values[0][1] != parsed_values[1][1]:
        raise ValueError(
            "native-qa.json created_at and created_at_utc must represent the same instant"
        )

    # Prefer the canonical key when present; otherwise return the legacy alias.
    selected = qa.get("created_at") if "created_at" in qa else qa["created_at_utc"]
    return str(selected)
VIEWPORT_NAMES = {
    "1440x900": "desktop",
    "768x900": "tablet",
    "390x844": "mobile",
    "desktop": "desktop",
    "tablet": "tablet",
    "mobile": "mobile",
}
CHECK_ALIASES = {
    "rendered_template_credits_absent": "template_attribution_comments",
    "no_unsafe_forms_or_file_uploads": "no_file_upload_controls",
    "standalone_html_document_integrity": "standalone_dependency_free_html",
}
REQUIRED_VIEWPORT_CHECKS = {
    "desktop": "browser_desktop_1440x900",
    "tablet": "browser_tablet_contact_768x900",
    "mobile": "browser_mobile_390x844",
}


def _viewport_result(name: str, item: dict[str, object], browser_status: object) -> dict[str, object]:
    """Derive a viewport result only from explicit geometry/accessibility evidence."""
    requirements = {
        "horizontal_overflow": False,
        "h1_visible": True,
        "hero_primary_cta_visible": True,
        "hero_primary_cta_in_first_viewport": True,
        "contact_card_within_viewport": True,
    }
    errors = [
        f"{field} expected {expected!r}, found {item.get(field)!r}"
        for field, expected in requirements.items()
        if item.get(field) is not expected
    ]
    contrast = item.get("minimum_visible_cta_contrast")
    if not isinstance(contrast, (int, float)) or isinstance(contrast, bool) or contrast < 4.5:
        errors.append("minimum_visible_cta_contrast must be at least 4.5")
    if browser_status != "PASS":
        errors.append("browser_qa_status did not PASS")
    return {
        **item,
        "name": name,
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
    }


def normalize_current_report(qa: dict[str, object]) -> None:
    """Adapt supported published worker QA shapes to the verifier's canonical model.

    This mutates only the verifier's in-memory JSON object. It never rewrites
    native-qa.json in the private repository or changes the original runtime label.
    """
    if qa.get("schema_version") == "1.0":
        qa["schema_version"] = 1

    # The current worker contract calls the three records "candidates"; the
    # verifier's canonical internal name is "candidate_results". Retain support
    # for already-normalized reports as well.
    records = qa.get("candidate_results")
    if not isinstance(records, list):
        records = qa.get("candidates")
        if isinstance(records, list):
            qa["candidate_results"] = records
    if not isinstance(records, list):
        return

    all_safe = True
    for record in records:
        if not isinstance(record, dict):
            all_safe = False
            continue

        if record.get("slot_id") in SLOT_NAMES:
            record["slot_id"] = SLOT_NAMES[record["slot_id"]]

        # Current worker reports store template metadata as an object
        # (including name, signature_id, and reference URLs). The verifier's
        # canonical candidate record validates the template's display name
        # against the assigned slot; retain that name without discarding the
        # original published report or its other metadata.
        template = record.get("template")
        if isinstance(template, dict):
            template_name = template.get("name")
            if isinstance(template_name, str) and template_name.strip():
                record["template"] = template_name

        safety = record.get("delivery_safety")
        if not isinstance(safety, dict):
            safety = {}
        delivery_checks = []
        for name in sorted(DELIVERY_SAFETY_CHECKS):
            item = safety.get(name)
            if (
                not isinstance(item, dict)
                or item.get("status") != "PASS"
                or not isinstance(item.get("evidence"), str)
                or not item["evidence"].strip()
            ):
                all_safe = False
                continue
            delivery_checks.append({
                "name": name,
                "status": "PASS",
                "finding": item["evidence"],
            })
        record["delivery_checks"] = delivery_checks
        record["delivery_status"] = (
            "VERIFIED" if len(delivery_checks) == len(DELIVERY_SAFETY_CHECKS)
            else "UNVERIFIED"
        )

        raw_checks = record.get("checks")
        checks = raw_checks if isinstance(raw_checks, list) else []
        normalized_checks = []
        for check in checks:
            if not isinstance(check, dict):
                continue
            entry = dict(check)
            name = entry.get("name", entry.get("id"))
            if isinstance(name, str):
                entry["name"] = CHECK_ALIASES.get(name, name)
            normalized_checks.append(entry)

        # The current report records one complete browser matrix. Expand it into
        # the three independently required viewport attestations after checking
        # each viewport's explicit geometry and contrast measurements.
        raw_viewports = record.get("viewports")
        normalized_viewports = []
        viewport_statuses = {}
        if isinstance(raw_viewports, dict):
            for raw_name, item in raw_viewports.items():
                name = VIEWPORT_NAMES.get(raw_name)
                if name is None or not isinstance(item, dict):
                    continue
                result = _viewport_result(name, item, record.get("browser_qa_status"))
                normalized_viewports.append(result)
                viewport_statuses[name] = result["status"]
        elif isinstance(raw_viewports, list):
            for item in raw_viewports:
                if not isinstance(item, dict):
                    continue
                name = item.get("name")
                if name in REQUIRED_VIEWPORT_CHECKS:
                    result = dict(item)
                    result.setdefault("errors", [])
                    normalized_viewports.append(result)
                    viewport_statuses[name] = result.get("status")

        for viewport_name, check_name in REQUIRED_VIEWPORT_CHECKS.items():
            status = viewport_statuses.get(viewport_name)
            if status is None:
                status = "FAIL"
            normalized_checks.append({
                "name": check_name,
                "status": status,
                "summary": f"Normalized {viewport_name} viewport evidence.",
            })
        record["viewports"] = normalized_viewports

        # Canonical static checks can be satisfied by the current report's
        # explicit delivery-safety attestations, not by an inferred overall PASS.
        safety_names = {
            "no_file_upload_controls": "no_unsafe_forms_or_file_uploads",
            "standalone_dependency_free_html": "standalone_html_document_integrity",
        }
        for canonical, safety_name in safety_names.items():
            if not any(item.get("name") == canonical for item in normalized_checks):
                item = safety.get(safety_name)
                normalized_checks.append({
                    "name": canonical,
                    "status": item.get("status") if isinstance(item, dict) else "UNVERIFIED",
                    "summary": item.get("evidence", "") if isinstance(item, dict) else "",
                })
        record["checks"] = normalized_checks

        checks_by_name = {
            item.get("name"): item
            for item in normalized_checks
            if isinstance(item, dict)
        }
        static_ids = {
            "exact_saved_bytes_and_static_requirements",
            "no_file_upload_controls",
            "standalone_dependency_free_html",
        }
        static_pass = all(
            isinstance(checks_by_name.get(name), dict)
            and checks_by_name[name].get("status") == "PASS"
            for name in static_ids
        )
        record["static_check_status"] = "PASS" if static_pass else "FAIL"
        record.setdefault("static_errors", [])
        if not static_pass and not record["static_errors"]:
            record["static_errors"] = [
                "One or more required static delivery checks did not pass"
            ]
        record.setdefault("failures", [])
        browser_pass = (
            record.get("browser_qa_status") == "PASS"
            and set(viewport_statuses) == set(REQUIRED_VIEWPORT_CHECKS)
            and all(status == "PASS" for status in viewport_statuses.values())
        )
        record["status"] = (
            "PASS" if browser_pass and static_pass
            else record.get("status", "FAIL")
        )

    # Delivery approval is derived only from all explicit per-candidate safety
    # attestations. QA status itself remains the worker's original assertion.
    qa["delivery_status"] = (
        "VERIFIED" if all_safe and len(records) == 3 else "UNVERIFIED"
    )
