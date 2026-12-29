#!/usr/bin/env python3
"""Reconstruct a full file from chronological GitHub unified diff patches.

Used in the Gemini App workspace fallback when single-file GitHub MCP reads
return only a blob SHA without inline file contents. Fails closed if any hunk
context mismatches or if the reconstructed Git blob SHA-1 does not match the
expected remote SHA.

Input JSON format:
    ["@@ -0,0 +1,N @@\\n+...", "@@ -1,N +1,M @@\\n ..."]
    or [{"patch": "..."}, ...]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
NO_EOL_MARKER = r"\ No newline at end of file"


def apply_unified_patch(
    lines: list[str], patch_text: str, is_initial: bool = False
) -> tuple[list[str], bool]:
    patch_lines = patch_text.splitlines(keepends=False)
    if is_initial:
        out: list[str] = []
        started = False
        trailing_nl = True
        for pl in patch_lines:
            if HUNK_RE.match(pl):
                started = True
                continue
            if not started:
                continue
            if pl == NO_EOL_MARKER:
                trailing_nl = False
            elif pl.startswith("+"):
                out.append(pl[1:])
        return out, trailing_nl

    result = list(lines)
    offset = 0
    i = 0
    trailing_nl = True
    while i < len(patch_lines):
        m = HUNK_RE.match(patch_lines[i])
        if not m:
            i += 1
            continue
        old_start = int(m.group(1))
        idx = old_start - 1 + offset
        i += 1
        new_chunk: list[str] = []
        old_consumed = 0
        while i < len(patch_lines) and not HUNK_RE.match(patch_lines[i]):
            pl = patch_lines[i]
            if pl == NO_EOL_MARKER:
                if i > 0 and patch_lines[i - 1].startswith("+"):
                    trailing_nl = False
                i += 1
                continue
            if not pl:
                raise ValueError("Unexpected empty line inside unified diff hunk.")
            tag, content = pl[0], pl[1:]
            pos = idx + old_consumed
            if tag == " ":
                if pos >= len(result) or result[pos] != content:
                    actual = result[pos] if pos < len(result) else "<EOF>"
                    raise ValueError(
                        f"Context mismatch at line {pos + 1}: "
                        f"expected {actual!r}, got {content!r}"
                    )
                new_chunk.append(content)
                old_consumed += 1
            elif tag == "-":
                if pos >= len(result) or result[pos] != content:
                    actual = result[pos] if pos < len(result) else "<EOF>"
                    raise ValueError(
                        f"Delete mismatch at line {pos + 1}: "
                        f"expected {actual!r}, got {content!r}"
                    )
                old_consumed += 1
            elif tag == "+":
                new_chunk.append(content)
            else:
                raise ValueError(f"Unexpected diff line prefix: {pl!r}")
            i += 1
        result[idx : idx + old_consumed] = new_chunk
        offset += len(new_chunk) - old_consumed
    return result, trailing_nl


def reconstruct_from_patches(patches: list[str]) -> bytes:
    if not patches:
        raise ValueError("Patch list is empty.")
    lines, trailing_nl = apply_unified_patch([], patches[0], is_initial=True)
    for patch in patches[1:]:
        lines, trailing_nl = apply_unified_patch(lines, patch, is_initial=False)
    text = "\n".join(lines) + ("\n" if trailing_nl else "")
    return text.encode("utf-8")


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Replay chronological GitHub unified diff patches and verify Git blob SHA-1."
    )
    parser.add_argument(
        "--patches-json",
        required=True,
        help="Path to JSON file containing chronological unified diff patch strings (or dicts with 'patch').",
    )
    parser.add_argument(
        "--expected-sha",
        help="Expected live Git blob SHA-1 from GitHub get_file_contents. Fails closed on mismatch.",
    )
    parser.add_argument(
        "--output",
        help="Optional output path to write the verified reconstructed bytes.",
    )
    args = parser.parse_args()

    raw_items = json.loads(Path(args.patches_json).read_text(encoding="utf-8"))
    if not isinstance(raw_items, list):
        raise SystemExit("ERROR: patches JSON must be a list.")
    patches: list[str] = []
    for item in raw_items:
        if isinstance(item, str):
            patches.append(item)
        elif isinstance(item, dict) and isinstance(item.get("patch"), str):
            patches.append(item["patch"])
        else:
            raise SystemExit("ERROR: each item must be a patch string or dict with a 'patch' string.")

    data = reconstruct_from_patches(patches)
    blob_sha = git_blob_sha1(data)
    sha256 = hashlib.sha256(data).hexdigest()

    if args.expected_sha and blob_sha != args.expected_sha.lower():
        print(
            f"SHA_MISMATCH: reconstructed={blob_sha} expected={args.expected_sha.lower()} bytes={len(data)}",
            file=sys.stderr,
        )
        return 1

    if args.output:
        Path(args.output).write_bytes(data)

    print(
        json.dumps(
            {
                "status": "OK",
                "bytes": len(data),
                "git_blob_sha1": blob_sha,
                "sha256": sha256,
                "verified_against_expected": bool(args.expected_sha),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
