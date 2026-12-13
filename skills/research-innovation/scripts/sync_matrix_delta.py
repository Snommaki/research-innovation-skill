#!/usr/bin/env python3
"""Incremental synchronizer between local literature sources and matrix_index.csv.

Pure Python 3.10+ stdlib. Supports four input adapters:
  1. --index-json : generic library_index.json (from ingest_paper.py or custom exports)
  2. --bibtex     : standard .bib files
  3. --zotero-csv : standard Zotero CSV exports
  4. --scan-dir   : recursive folder scan of .pdf and .md papers with --ignore-dirs

Never overwrites human- or agent-curated synthesis columns (research_problem, method,
core_conclusion, limitations, innovation_hooks, is_core) and never downgrades verified
reading_depth (L0 < L1 < L2 < L3).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MATRIX_FIELDS = [
    "paper_id",
    "title_key",
    "original_title",
    "year",
    "category",
    "doi_or_id",
    "entry_path",
    "archive_status",
    "reading_depth",
    "is_core",
    "research_problem",
    "method",
    "core_conclusion",
    "limitations",
    "innovation_hooks",
    "last_synced_at",
]

PRESERVED_CURATED_FIELDS = (
    "is_core",
    "research_problem",
    "method",
    "core_conclusion",
    "limitations",
    "innovation_hooks",
)

DEPTH_RANK = {"L0": 0, "L1": 1, "L2": 2, "L3": 3}
DEFAULT_IGNORE_DIRS = ("legacy", "archive", "backup", ".git", "__pycache__")


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def norm_doi(doi: str) -> str:
    s = (doi or "").strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s.rstrip(".,;)")


def norm_title(value: str) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", (value or "").lower())


def extract_year(text: str) -> str:
    m = re.search(r"(?<!\d)(19\d{2}|20\d{2})(?!\d)", text or "")
    return m.group(1) if m else ""


def max_depth(depth_a: str, depth_b: str) -> str:
    da = depth_a if depth_a in DEPTH_RANK else "L0"
    db = depth_b if depth_b in DEPTH_RANK else "L0"
    return da if DEPTH_RANK[da] >= DEPTH_RANK[db] else db


def make_paper_id(doi_or_id: str, title: str) -> str:
    nd = norm_doi(doi_or_id)
    if nd:
        return "doi_" + hashlib.sha1(nd.encode("utf-8")).hexdigest()[:12]
    nt = norm_title(title) or "untitled"
    return "doc_" + hashlib.sha1(nt.encode("utf-8")).hexdigest()[:12]


def sanitize_entry_path(
    raw_path: str,
    *,
    base_dir: Path | None = None,
    keep_abs_paths: bool = False,
) -> str:
    """Strip host-specific absolute directory prefixes by default to prevent username leakage."""
    s = (raw_path or "").strip()
    if not s:
        return ""
    # Handle Zotero semicolon-delimited multi-attachment fields
    first = next((part.strip() for part in re.split(r"(?<!\\);", s) if part.strip()), "")
    if not first:
        return ""
    # Handle JabRef / BetterBibTeX `desc:path:TYPE` format (e.g. `:C\:/Users/.../a.pdf:PDF` or `:file:///.../a.pdf:PDF`)
    # Avoid treating bare `file:/` or `file://` URIs (without JabRef wrapper) as `desc:path:TYPE`.
    jabref_parts = re.split(r"(?<!\\):", first)
    is_bare_file_uri = first.lower().startswith("file:/")
    has_jabref_tail = bool(re.fullmatch(r"[A-Za-z0-9_-]{1,8}", jabref_parts[-1].strip())) if jabref_parts else False
    if not is_bare_file_uri and len(jabref_parts) >= 3 and (first.startswith(":") or has_jabref_tail):
        inner = ":".join(jabref_parts[1:-1]).strip()
        if inner:
            first = inner

    first = first.replace("\\:", ":").replace("\\;", ";").strip()
    posix = first.replace("\\", "/")

    if keep_abs_paths:
        return posix

    is_file_uri = first.lower().startswith("file:/")
    if is_file_uri:
        parsed = urllib.parse.urlparse(first)
        uri_path = urllib.parse.unquote(parsed.path or "")
        if parsed.netloc and parsed.netloc.lower() != "localhost":
            uri_path = f"//{parsed.netloc}{uri_path}"
        if re.match(r"^/[A-Za-z]:[/\\]", uri_path):
            uri_path = uri_path[1:]
        first = uri_path
        posix = first.replace("\\", "/")

    if base_dir is not None:
        try:
            return Path(first).resolve().relative_to(base_dir.resolve()).as_posix()
        except (ValueError, OSError):
            pass

    is_abs = bool(
        is_file_uri
        or re.match(r"^[A-Za-z]:/", posix)
        or posix.startswith(("/", "//", "~/"))
        or posix == "~"
        or os.path.isabs(first)
    )
    if is_abs:
        return posix.rstrip("/").rsplit("/", 1)[-1]
    return posix


def _doi_conflict(doi_a: str, doi_b: str) -> bool:
    return bool(doi_a and doi_b and doi_a != doi_b)


def read_json_index(json_path: Path, *, keep_abs_paths: bool = False) -> list[dict[str, str]]:
    raw = json.loads(json_path.read_text(encoding="utf-8"))
    items = raw.get("papers", []) if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
    out: list[dict[str, str]] = []
    for item in items:
        title = str(item.get("title") or item.get("original_title") or "").strip()
        doi = norm_doi(str(item.get("doi") or item.get("doi_or_id") or ""))
        if not title and not doi:
            continue
        entry_path = sanitize_entry_path(str(item.get("entry_path") or ""), keep_abs_paths=keep_abs_paths)
        status = str(item.get("archive_status") or ("archived_pdf" if entry_path else "metadata_only"))
        out.append(
            {
                "paper_id": str(item.get("paper_id") or make_paper_id(doi, title)),
                "original_title": title or doi,
                "year": str(item.get("year") or extract_year(title)),
                "category": str(item.get("category") or "general"),
                "doi_or_id": doi,
                "entry_path": entry_path,
                "archive_status": status,
                "reading_depth": str(item.get("reading_depth") or "L0"),
                "is_core": str(item.get("is_core") or "0"),
                "research_problem": str(item.get("research_problem") or ""),
                "method": str(item.get("method") or ""),
                "core_conclusion": str(item.get("core_conclusion") or ""),
                "limitations": str(item.get("limitations") or ""),
                "innovation_hooks": str(item.get("innovation_hooks") or ""),
            }
        )
    return out


def _strip_bib_braces(val: str) -> str:
    v = val.strip().rstrip(",").strip()
    while (v.startswith("{") and v.endswith("}")) or (v.startswith('"') and v.endswith('"')):
        v = v[1:-1].strip()
    v = re.sub(r"[{}]", "", v)
    return re.sub(r"\s+", " ", v)


def read_bibtex_records(bib_path: Path, *, keep_abs_paths: bool = False) -> list[dict[str, str]]:
    """Lightweight brace-balanced BibTeX parser using pure Python stdlib."""
    text = bib_path.read_text(encoding="utf-8-sig")
    entries: list[dict[str, str]] = []
    pos = 0
    n = len(text)
    while pos < n:
        at_idx = text.find("@", pos)
        if at_idx == -1:
            break
        brace_idx = text.find("{", at_idx)
        if brace_idx == -1:
            break
        entry_type = text[at_idx + 1 : brace_idx].strip().lower()
        if entry_type in {"comment", "preamble", "string"}:
            pos = brace_idx + 1
            continue
        depth = 0
        end_idx = brace_idx
        while end_idx < n:
            ch = text[end_idx]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
            end_idx += 1
        body = text[brace_idx + 1 : end_idx]
        pos = end_idx + 1

        comma_idx = body.find(",")
        if comma_idx == -1:
            continue
        citekey = body[:comma_idx].strip()
        rest = body[comma_idx + 1 :]

        fields: dict[str, str] = {}
        i = 0
        m = len(rest)
        while i < m:
            while i < m and rest[i] in " \t\r\n,":
                i += 1
            if i >= m:
                break
            eq_idx = rest.find("=", i)
            if eq_idx == -1:
                break
            k = rest[i:eq_idx].strip().lower()
            j = eq_idx + 1
            while j < m and rest[j] in " \t\r\n":
                j += 1
            if j >= m:
                break
            if rest[j] == "{":
                bd = 0
                start_v = j
                while j < m:
                    if rest[j] == "{":
                        bd += 1
                    elif rest[j] == "}":
                        bd -= 1
                        if bd == 0:
                            j += 1
                            break
                    j += 1
                raw_v = rest[start_v:j]
            elif rest[j] == '"':
                start_v = j
                j += 1
                while j < m and (rest[j] != '"' or rest[j - 1] == "\\"):
                    j += 1
                j += 1
                raw_v = rest[start_v:j]
            else:
                start_v = j
                while j < m and rest[j] not in ",\r\n":
                    j += 1
                raw_v = rest[start_v:j]
            fields[k] = _strip_bib_braces(raw_v)
            i = j

        title = fields.get("title", "").strip()
        doi = norm_doi(fields.get("doi", ""))
        if not title and not citekey:
            continue
        entry_path = sanitize_entry_path(fields.get("file", ""), keep_abs_paths=keep_abs_paths)
        entries.append(
            {
                "paper_id": citekey or make_paper_id(doi, title),
                "original_title": title or citekey,
                "year": fields.get("year", "") or extract_year(fields.get("date", "")),
                "category": fields.get("keywords", "").split(",")[0].strip() or entry_type,
                "doi_or_id": doi or citekey,
                "entry_path": entry_path,
                "archive_status": "archived_pdf" if entry_path else "metadata_only",
                "reading_depth": "L0",
            }
        )
    return entries


def read_zotero_csv(csv_path: Path, *, keep_abs_paths: bool = False) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            title = (row.get("Title") or row.get("title") or "").strip()
            doi = norm_doi(row.get("DOI") or row.get("doi") or "")
            if not title and not doi:
                continue
            year = (row.get("Publication Year") or row.get("Year") or row.get("year") or "").strip()
            raw_att = (row.get("File Attachments") or row.get("file") or "").strip()
            att = sanitize_entry_path(raw_att, keep_abs_paths=keep_abs_paths)
            cat = (row.get("Manual Tags") or row.get("Item Type") or "zotero").split(";")[0].strip()
            out.append(
                {
                    "paper_id": make_paper_id(doi, title),
                    "original_title": title or doi,
                    "year": year or extract_year(row.get("Date", "")),
                    "category": cat or "zotero",
                    "doi_or_id": doi or (row.get("Key") or ""),
                    "entry_path": att,
                    "archive_status": "archived_pdf" if att else "metadata_only",
                    "reading_depth": "L0",
                }
            )
    return out


def scan_literature_dir(scan_dir: Path, ignore_dirs: tuple[str, ...] = DEFAULT_IGNORE_DIRS) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    ignore_low = tuple(p.lower() for p in ignore_dirs)
    for path in sorted(scan_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".pdf", ".md"}:
            continue
        rel_parts = path.relative_to(scan_dir).parts
        if any(part.startswith(".") or part.lower().startswith(ignore_low) for part in rel_parts[:-1]):
            continue
        title = path.stem.replace("_", " ").strip()
        cat = rel_parts[0] if len(rel_parts) > 1 else "root"
        out.append(
            {
                "paper_id": make_paper_id("", title),
                "original_title": title,
                "year": extract_year(path.stem),
                "category": cat,
                "doi_or_id": "",
                "entry_path": path.relative_to(scan_dir).as_posix(),
                "archive_status": "local_md" if path.suffix.lower() == ".md" else "archived_pdf",
                "reading_depth": "L0",
            }
        )
    return out


def sync_matrix(
    records: list[dict[str, str]],
    matrix_path: Path,
    sync_report_path: Path | None = None,
    *,
    keep_abs_paths: bool = False,
) -> dict[str, int]:
    """Incrementally merge source records into matrix_index.csv preserving curated & custom columns."""
    existing_rows: list[dict[str, str]] = []
    existing_fieldnames: list[str] = []
    if matrix_path.exists():
        with matrix_path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            existing_fieldnames = [c for c in (reader.fieldnames or []) if c]
            existing_rows = list(reader)

    extra_fields = [c for c in existing_fieldnames if c not in MATRIX_FIELDS]
    out_fields = list(MATRIX_FIELDS) + extra_fields

    by_id: dict[str, int] = {}
    by_doi: dict[str, int] = {}
    by_tkey: dict[str, list[int]] = {}
    merged: list[dict[str, str]] = []
    ts = now_iso()
    scrubbed_indices: set[int] = set()

    for row in existing_rows:
        normed = {k: str(row.get(k, "") or "") for k in out_fields}
        cleaned_entry = sanitize_entry_path(normed["entry_path"], keep_abs_paths=keep_abs_paths)
        if cleaned_entry != normed["entry_path"]:
            normed["entry_path"] = cleaned_entry
            normed["last_synced_at"] = ts
            scrubbed_indices.add(len(merged))
        idx = len(merged)
        merged.append(normed)
        if normed["paper_id"]:
            by_id[normed["paper_id"]] = idx
        nd = norm_doi(normed["doi_or_id"])
        if nd:
            by_doi[nd] = idx
        if normed["title_key"]:
            by_tkey.setdefault(normed["title_key"], []).append(idx)

    added, updated, unchanged = 0, 0, 0

    for rec in records:
        pid = rec.get("paper_id") or make_paper_id(rec.get("doi_or_id", ""), rec.get("original_title", ""))
        nd = norm_doi(rec.get("doi_or_id", ""))
        tkey = norm_title(rec.get("original_title", ""))
        rec_entry = sanitize_entry_path(rec.get("entry_path", ""), keep_abs_paths=keep_abs_paths)

        match_idx = by_doi.get(nd) if nd else None
        if match_idx is None and pid in by_id:
            cand_idx = by_id[pid]
            if not _doi_conflict(nd, norm_doi(merged[cand_idx]["doi_or_id"])):
                match_idx = cand_idx
        if match_idx is None and tkey:
            for cand_idx in by_tkey.get(tkey, []):
                if not _doi_conflict(nd, norm_doi(merged[cand_idx]["doi_or_id"])):
                    match_idx = cand_idx
                    break

        if match_idx is not None:
            cur = dict(merged[match_idx])
            before = dict(cur)
            cur["original_title"] = rec.get("original_title") or cur["original_title"]
            cur["year"] = rec.get("year") or cur["year"]
            cur["category"] = rec.get("category") or cur["category"]
            cur["doi_or_id"] = nd or cur["doi_or_id"]
            if rec_entry:
                cur["entry_path"] = rec_entry
            cur["archive_status"] = rec.get("archive_status") or cur["archive_status"]
            cur["reading_depth"] = max_depth(cur.get("reading_depth", "L0"), rec.get("reading_depth", "L0"))
            for col in PRESERVED_CURATED_FIELDS:
                if not cur.get(col) and rec.get(col):
                    cur[col] = rec[col]
            cur["title_key"] = tkey or cur["title_key"]
            if cur["doi_or_id"]:
                by_doi[norm_doi(cur["doi_or_id"])] = match_idx
            was_scrubbed = match_idx in scrubbed_indices
            scrubbed_indices.discard(match_idx)
            if was_scrubbed or any(cur[k] != before[k] for k in MATRIX_FIELDS if k != "last_synced_at"):
                cur["last_synced_at"] = ts
                merged[match_idx] = cur
                updated += 1
            else:
                unchanged += 1
        else:
            row = {k: "" for k in out_fields}
            row.update(
                {
                    "paper_id": pid,
                    "title_key": tkey,
                    "original_title": rec.get("original_title", ""),
                    "year": rec.get("year", ""),
                    "category": rec.get("category", "general"),
                    "doi_or_id": nd or rec.get("doi_or_id", ""),
                    "entry_path": rec_entry,
                    "archive_status": rec.get("archive_status", "metadata_only"),
                    "reading_depth": rec.get("reading_depth") if rec.get("reading_depth") in DEPTH_RANK else "L0",
                    "is_core": rec.get("is_core", "0") or "0",
                    "research_problem": rec.get("research_problem", ""),
                    "method": rec.get("method", ""),
                    "core_conclusion": rec.get("core_conclusion", ""),
                    "limitations": rec.get("limitations", ""),
                    "innovation_hooks": rec.get("innovation_hooks", ""),
                    "last_synced_at": ts,
                }
            )
            idx = len(merged)
            merged.append(row)
            if pid not in by_id:
                by_id[pid] = idx
            if nd:
                by_doi[nd] = idx
            if tkey:
                by_tkey.setdefault(tkey, []).append(idx)
            added += 1

    updated += len(scrubbed_indices)

    matrix_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = matrix_path.with_suffix(matrix_path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=out_fields)
        writer.writeheader()
        writer.writerows(merged)
    os.replace(tmp, matrix_path)

    stats = {"total": len(merged), "added": added, "updated": updated, "unchanged": unchanged}
    if sync_report_path:
        sync_report_path.parent.mkdir(parents=True, exist_ok=True)
        report = (
            f"# Knowledge Matrix Delta Sync Log\n\n"
            f"- Synced At: `{ts}`\n"
            f"- Total Papers: `{stats['total']}`\n"
            f"- Added: `{stats['added']}` | Updated: `{stats['updated']}` | Unchanged: `{stats['unchanged']}`\n"
        )
        sync_report_path.write_text(report, encoding="utf-8")
    return stats


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Incrementally sync literature metadata/files into matrix_index.csv.")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--index-json", type=Path, help="Path to library_index.json.")
    src.add_argument("--bibtex", type=Path, help="Path to BibTeX .bib file.")
    src.add_argument("--zotero-csv", type=Path, help="Path to Zotero CSV export.")
    src.add_argument("--scan-dir", type=Path, help="Directory of local PDF/Markdown papers to scan.")
    p.add_argument("--ignore-dirs", type=str, default=",".join(DEFAULT_IGNORE_DIRS), help="Comma-separated subfolder prefixes to skip in --scan-dir.")
    p.add_argument("--keep-abs-paths", action="store_true", help="Keep original absolute attachment paths instead of sanitizing to basenames.")
    p.add_argument("--matrix", type=Path, required=True, help="Output matrix_index.csv path.")
    p.add_argument("--sync-report", type=Path, default=None, help="Optional Markdown delta log path.")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.index_json:
        recs = read_json_index(args.index_json, keep_abs_paths=args.keep_abs_paths)
    elif args.bibtex:
        recs = read_bibtex_records(args.bibtex, keep_abs_paths=args.keep_abs_paths)
    elif args.zotero_csv:
        recs = read_zotero_csv(args.zotero_csv, keep_abs_paths=args.keep_abs_paths)
    else:
        ignores = tuple(s.strip() for s in args.ignore_dirs.split(",") if s.strip())
        recs = scan_literature_dir(args.scan_dir, ignore_dirs=ignores)

    stats = sync_matrix(recs, args.matrix, args.sync_report, keep_abs_paths=args.keep_abs_paths)
    print(json.dumps(stats, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
