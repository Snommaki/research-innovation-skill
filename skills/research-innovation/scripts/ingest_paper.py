#!/usr/bin/env python3
"""Local-first paper ingestion & PDF verification utility (pure Python 3.10+ stdlib).

Safely verifies local PDFs (%PDF- magic header + minimum byte threshold), computes
SHA-256 hashes to prevent duplicate archiving, matches against existing metadata-only
records in a generic library_index.json, optionally fetches Crossref metadata by DOI,
and triggers incremental knowledge matrix synchronization.

Never bypasses paywalls, CAPTCHAs, or anti-bot protections.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import certifi

    SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except Exception:
    SSL_CTX = ssl.create_default_context()


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def norm_doi(doi: str) -> str:
    s = (doi or "").strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s.rstrip(".,;)")


def norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", (title or "").lower())


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_pdf_file(path: Path, min_bytes: int = 10240) -> tuple[bool, str]:
    """Verify file existence, minimum byte size, and %PDF- magic header."""
    if not path.is_file():
        return False, "file_not_found"
    size = path.stat().st_size
    if size < min_bytes:
        return False, f"file_too_small({size} bytes < {min_bytes})"
    head = path.read_bytes()[:8]
    if not head.startswith(b"%PDF-"):
        return False, f"invalid_pdf_header({head!r})"
    return True, f"ok({size} bytes)"


def sanitize_filename(text: str, max_len: int = 80) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|\r\n\t]+', "_", (text or "").strip())
    cleaned = re.sub(r"\s+", "_", cleaned).strip("._")
    return (cleaned[:max_len] or "untitled")


def make_paper_id(doi: str, title: str, fallback: str = "") -> str:
    d = norm_doi(doi)
    if d:
        return "doi_" + hashlib.sha1(d.encode("utf-8")).hexdigest()[:12]
    key = norm_title(title) or norm_title(fallback)
    return "doc_" + hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]


def fetch_crossref_metadata(doi: str, timeout: int = 12) -> dict[str, Any]:
    """Fetch public bibliographic metadata from Crossref for a verified DOI."""
    d = norm_doi(doi)
    if not d:
        return {}
    url = f"https://api.crossref.org/works/{urllib.parse.quote(d)}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "ResearchInnovationSkill/1.0 (mailto:opensource@example.org)",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        msg = payload.get("message", {})
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        year = ""
        for field in ("published-print", "published-online", "issued"):
            parts = (msg.get(field) or {}).get("date-parts") or []
            if parts and parts[0]:
                year = str(parts[0][0])
                break
        authors_list = msg.get("author") or []
        first_author = ""
        if authors_list:
            first_author = authors_list[0].get("family") or authors_list[0].get("name") or ""
        return {"title": title, "year": year, "authors": first_author, "doi": d}
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return {}


def load_index(index_path: Path) -> list[dict[str, Any]]:
    if not index_path.exists():
        return []
    raw = json.loads(index_path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        return list(raw.get("papers", []))
    if isinstance(raw, list):
        return list(raw)
    return []


def save_index_atomic(index_path: Path, records: list[dict[str, Any]]) -> None:
    index_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = index_path.with_suffix(index_path.suffix + ".tmp")
    payload = {"schema_version": "1.0", "updated_at": now_iso(), "papers": records}
    tmp_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp_path, index_path)


def find_matching_record(
    records: list[dict[str, Any]],
    *,
    sha256: str = "",
    doi: str = "",
    title: str = "",
    stem: str = "",
) -> tuple[int | None, str]:
    nd = norm_doi(doi)
    nt = norm_title(title)
    ns = norm_title(stem)

    if sha256:
        for idx, rec in enumerate(records):
            if rec.get("sha256") == sha256:
                return idx, "sha256"
    if nd:
        for idx, rec in enumerate(records):
            if norm_doi(rec.get("doi", "")) == nd:
                return idx, "doi"
    if nt:
        for idx, rec in enumerate(records):
            rec_doi = norm_doi(rec.get("doi", ""))
            if nd and rec_doi and rec_doi != nd:
                continue
            if norm_title(rec.get("title", "")) == nt:
                return idx, "title"
    if ns and len(ns) >= 12:
        for idx, rec in enumerate(records):
            rec_doi = norm_doi(rec.get("doi", ""))
            if nd and rec_doi and rec_doi != nd:
                continue
            r_nt = norm_title(rec.get("title", ""))
            if r_nt and (ns in r_nt or r_nt in ns):
                return idx, "filename_stem"
    return None, ""


def unique_dest_path(target_dir: Path, year: str, first_author: str, title: str) -> Path:
    parts = [
        sanitize_filename(val, lim)
        for val, lim in ((year.strip(), 16), (first_author.strip(), 24), (title.strip(), 64))
        if val
    ]
    base = "_".join(parts) or "paper"
    cand = target_dir / f"{base}.pdf"
    counter = 2
    while cand.exists():
        cand = target_dir / f"{base}_{counter}.pdf"
        counter += 1
    return cand


def ingest_single_pdf(
    library_dir: Path,
    index_path: Path,
    pdf_path: Path,
    *,
    doi: str = "",
    title: str = "",
    year: str = "",
    authors: str = "",
    category: str = "general",
    reading_depth: str = "L0",
    min_bytes: int = 10240,
    fetch_metadata: bool = False,
) -> dict[str, Any]:
    """Validate and archive a local PDF into library_dir and update library_index.json."""
    ok, reason = verify_pdf_file(pdf_path, min_bytes=min_bytes)
    if not ok:
        return {"status": "rejected_invalid_pdf", "reason": reason, "source": str(pdf_path)}

    records = load_index(index_path)
    file_hash = sha256_file(pdf_path)

    nd = norm_doi(doi)
    meta = fetch_crossref_metadata(nd) if (fetch_metadata and nd) else {}
    eff_title = title.strip() or meta.get("title", "") or pdf_path.stem
    eff_year = year.strip() or meta.get("year", "")
    eff_authors = authors.strip() or meta.get("authors", "")

    match_idx, match_reason = find_matching_record(
        records,
        sha256=file_hash,
        doi=nd,
        title=eff_title,
        stem=pdf_path.stem,
    )

    if match_reason == "sha256" and match_idx is not None:
        return {
            "status": "duplicate_sha256",
            "paper_id": records[match_idx].get("paper_id"),
            "entry_path": records[match_idx].get("entry_path"),
        }

    # Resolve final category and copy verified PDF
    existing = records[match_idx] if match_idx is not None else {}
    eff_cat = sanitize_filename(category or existing.get("category", "") or "general", 48)
    eff_year = eff_year or str(existing.get("year", ""))
    eff_title = title.strip() or existing.get("title", "") or eff_title
    eff_authors = authors.strip() or existing.get("authors", "") or eff_authors

    dest_dir = library_dir / eff_cat
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_pdf = unique_dest_path(dest_dir, eff_year, eff_authors, eff_title)
    if pdf_path.resolve() != dest_pdf.resolve():
        shutil.copy2(pdf_path, dest_pdf)

    rel_entry = dest_pdf.relative_to(library_dir).as_posix()
    if match_idx is not None:
        rec = dict(existing)
        rec.update(
            {
                "title": eff_title,
                "year": eff_year,
                "authors": eff_authors,
                "doi": nd or norm_doi(rec.get("doi", "")),
                "category": rec.get("category") or eff_cat,
                "entry_path": rel_entry,
                "archive_status": "archived_pdf",
                "sha256": file_hash,
                "updated_at": now_iso(),
            }
        )
        records[match_idx] = rec
        status = "attached_existing"
    else:
        pid = make_paper_id(nd, eff_title, pdf_path.stem)
        rec = {
            "paper_id": pid,
            "title": eff_title,
            "year": eff_year,
            "authors": eff_authors,
            "doi": nd,
            "category": eff_cat,
            "entry_path": rel_entry,
            "archive_status": "archived_pdf",
            "reading_depth": reading_depth,
            "sha256": file_hash,
            "added_at": now_iso(),
            "updated_at": now_iso(),
        }
        records.append(rec)
        status = "added_new"

    save_index_atomic(index_path, records)
    return {"status": status, "paper_id": rec["paper_id"], "entry_path": rel_entry, "sha256": file_hash}


def attach_folder(
    library_dir: Path,
    index_path: Path,
    attach_dir: Path,
    *,
    category: str = "general",
    min_bytes: int = 10240,
) -> list[dict[str, Any]]:
    """Scan a download folder and ingest or attach every valid PDF cleanly."""
    results: list[dict[str, Any]] = []
    if not attach_dir.is_dir():
        return results
    for pdf in sorted(attach_dir.glob("*.pdf")):
        res = ingest_single_pdf(
            library_dir=library_dir,
            index_path=index_path,
            pdf_path=pdf,
            category=category,
            min_bytes=min_bytes,
            fetch_metadata=False,
        )
        results.append(res)
    return results


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Verify, deduplicate, and ingest local papers into library_index.json.")
    p.add_argument("--library-dir", type=Path, required=True, help="Root directory storing archived papers.")
    p.add_argument("--index-file", type=Path, default=None, help="JSON index path (default: <library-dir>/library_index.json).")
    p.add_argument("--pdf", type=Path, default=None, help="Single local PDF file to ingest.")
    p.add_argument("--attach-dir", type=Path, default=None, help="Directory of downloaded PDFs to scan & attach.")
    p.add_argument("--doi", type=str, default="", help="DOI associated with --pdf.")
    p.add_argument("--title", type=str, default="", help="Explicit paper title.")
    p.add_argument("--year", type=str, default="", help="4-digit publication year.")
    p.add_argument("--authors", type=str, default="", help="First author or author list.")
    p.add_argument("--category", type=str, default="general", help="Topic subfolder name inside --library-dir.")
    p.add_argument("--min-bytes", type=int, default=10240, help="Minimum byte size for a valid PDF (default: 10240).")
    p.add_argument("--fetch-metadata", action="store_true", help="Optionally query Crossref API for public DOI metadata.")
    p.add_argument("--matrix", type=Path, default=None, help="Optional matrix_index.csv path to sync immediately.")
    p.add_argument("--sync-report", type=Path, default=None, help="Optional delta sync Markdown report path.")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    library_dir: Path = args.library_dir
    index_path: Path = args.index_file or (library_dir / "library_index.json")

    if not args.pdf and not args.attach_dir:
        print("Error: specify either --pdf or --attach-dir.", file=sys.stderr)
        return 2

    if args.pdf:
        res = ingest_single_pdf(
            library_dir=library_dir,
            index_path=index_path,
            pdf_path=args.pdf,
            doi=args.doi,
            title=args.title,
            year=args.year,
            authors=args.authors,
            category=args.category,
            min_bytes=args.min_bytes,
            fetch_metadata=args.fetch_metadata,
        )
        print(json.dumps(res, ensure_ascii=False))
        if res["status"] == "rejected_invalid_pdf":
            return 1

    if args.attach_dir:
        results = attach_folder(
            library_dir=library_dir,
            index_path=index_path,
            attach_dir=args.attach_dir,
            category=args.category,
            min_bytes=args.min_bytes,
        )
        print(json.dumps(results, ensure_ascii=False))

    if args.matrix:
        sync_script = Path(__file__).resolve().with_name("sync_matrix_delta.py")
        cmd = [sys.executable, str(sync_script), "--index-json", str(index_path), "--matrix", str(args.matrix)]
        if args.sync_report:
            cmd.extend(["--sync-report", str(args.sync_report)])
        proc = subprocess.run(cmd, check=False)
        return proc.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
