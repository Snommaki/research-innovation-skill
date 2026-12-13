#!/usr/bin/env python3
"""Unit tests for research-innovation ingestion and incremental matrix sync scripts."""

from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "skills" / "research-innovation" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import ingest_paper  # noqa: E402
import sync_matrix_delta  # noqa: E402


def make_fake_pdf(path: Path, size: int = 12000) -> Path:
    body = b"%PDF-1.4\n% synthetic valid header for test\n" + b"0" * max(0, size - 40) + b"\n%%EOF\n"
    path.write_bytes(body)
    return path


class TestResearchInnovationScripts(unittest.TestCase):
    def test_verify_pdf_rejects_html_and_small_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            html_file = tmp_dir / "paywall.pdf"
            html_file.write_bytes(b"<!DOCTYPE html><html>Captcha</html>" * 500)
            ok, reason = ingest_paper.verify_pdf_file(html_file)
            self.assertFalse(ok)
            self.assertIn("invalid_pdf_header", reason)

            tiny_pdf = tmp_dir / "tiny.pdf"
            tiny_pdf.write_bytes(b"%PDF-1.4\n%%EOF")
            ok2, reason2 = ingest_paper.verify_pdf_file(tiny_pdf)
            self.assertFalse(ok2)
            self.assertIn("file_too_small", reason2)

            good_pdf = make_fake_pdf(tmp_dir / "good.pdf")
            ok3, _ = ingest_paper.verify_pdf_file(good_pdf)
            self.assertTrue(ok3)

    def test_ingest_dedup_and_inplace_attachment(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            lib_dir = tmp_dir / "library"
            idx_path = lib_dir / "library_index.json"
            lib_dir.mkdir(parents=True)

            # Seed metadata-only entry
            idx_path.write_text(
                json.dumps(
                    {
                        "papers": [
                            {
                                "paper_id": "doi_seed",
                                "title": "Physics Guided Battery Aging Study",
                                "year": "2024",
                                "authors": "Zhang",
                                "doi": "10.1000/test-battery-2024",
                                "category": "battery",
                                "entry_path": "",
                                "archive_status": "metadata_only",
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            dl_dir = tmp_dir / "downloads"
            dl_dir.mkdir()
            pdf1 = make_fake_pdf(dl_dir / "Physics Guided Battery Aging Study.pdf")

            res1 = ingest_paper.attach_folder(lib_dir, idx_path, dl_dir, category="general")
            self.assertEqual(len(res1), 1)
            self.assertEqual(res1[0]["status"], "attached_existing")

            # Duplicate SHA-256 must not create a second entry or overwrite
            pdf2 = make_fake_pdf(dl_dir / "duplicate_copy.pdf")
            res2 = ingest_paper.ingest_single_pdf(lib_dir, idx_path, pdf2, title="Another Copy")
            self.assertEqual(res2["status"], "duplicate_sha256")

            # New PDF adds cleanly
            pdf3 = tmp_dir / "fresh.pdf"
            pdf3.write_bytes(b"%PDF-1.4\n% unique content " + b"1" * 12000)
            res3 = ingest_paper.ingest_single_pdf(
                lib_dir, idx_path, pdf3, doi="10.1000/new-2025", title="Causal Time Series", year="2025", category="timeseries"
            )
            self.assertEqual(res3["status"], "added_new")
            self.assertNotIn("\\", res3["entry_path"])
            saved = ingest_paper.load_index(idx_path)
            self.assertEqual(len(saved), 2)
            self.assertEqual(saved[0]["archive_status"], "archived_pdf")
            self.assertTrue((lib_dir / saved[0]["entry_path"]).exists())

    def test_zotero_and_bibtex_strip_absolute_paths_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            zcsv = tmp_dir / "zotero.csv"
            zcsv.write_text(
                "Title,Publication Year,DOI,Item Type,Manual Tags,File Attachments\n"
                r"Unix Attachment,2024,10.1000/u1,journalArticle,ml,/Users/alice/Zotero/storage/AB12/unix_paper.pdf" + "\n"
                r"Win Attachment,2024,10.1000/w1,journalArticle,ml,C:\Users\bob\Documents\win_paper.pdf; C:\extra.pdf" + "\n",
                encoding="utf-8",
            )
            recs_sanitized = sync_matrix_delta.read_zotero_csv(zcsv)
            self.assertEqual(recs_sanitized[0]["entry_path"], "unix_paper.pdf")
            self.assertEqual(recs_sanitized[1]["entry_path"], "win_paper.pdf")

            recs_kept = sync_matrix_delta.read_zotero_csv(zcsv, keep_abs_paths=True)
            self.assertIn("alice", recs_kept[0]["entry_path"])

            bib = tmp_dir / "jabref.bib"
            bib.write_text(
                "@article{jab2025,\n"
                "  title = {JabRef Path Test},\n"
                "  year = {2025},\n"
                "  doi = {10.1000/j1},\n"
                "  file = {:C\\:/Users/bob/papers/jab_paper.pdf:PDF}\n"
                "}\n"
                "@article{uri2025,\n"
                "  title = {JabRef File URI Test},\n"
                "  year = {2025},\n"
                "  doi = {10.1000/j2},\n"
                "  file = {:file:///C:/Users/bob/j_uri.pdf:PDF}\n"
                "}\n"
                "@article{single2025,\n"
                "  title = {JabRef Single Slash URI Test},\n"
                "  year = {2025},\n"
                "  doi = {10.1000/j3},\n"
                "  file = {:file:/C:/Users/bob/s.pdf:PDF}\n"
                "}\n",
                encoding="utf-8",
            )
            bib_recs = sync_matrix_delta.read_bibtex_records(bib)
            self.assertEqual(bib_recs[0]["entry_path"], "jab_paper.pdf")
            self.assertEqual(bib_recs[1]["entry_path"], "j_uri.pdf")
            self.assertEqual(bib_recs[2]["entry_path"], "s.pdf")

            # Verify bare file:// and file:/ URI variants (including short paths like file:///C:/a.pdf and %20)
            self.assertEqual(sync_matrix_delta.sanitize_entry_path("file:///C:/Users/alice/docs/uri_paper.pdf"), "uri_paper.pdf")
            self.assertEqual(sync_matrix_delta.sanitize_entry_path("file:///C:/a.pdf"), "a.pdf")
            self.assertEqual(sync_matrix_delta.sanitize_entry_path("file:/C:/Users/alice/single_slash.pdf"), "single_slash.pdf")
            self.assertEqual(sync_matrix_delta.sanitize_entry_path("file:/Users/alice/u.pdf"), "u.pdf")
            self.assertEqual(sync_matrix_delta.sanitize_entry_path("file:/C:/a.pdf"), "a.pdf")
            self.assertEqual(sync_matrix_delta.sanitize_entry_path("file:///Users/alice/my%20paper.pdf"), "my paper.pdf")
            self.assertEqual(sync_matrix_delta.sanitize_entry_path("file://localhost/Users/alice/local.pdf"), "local.pdf")
            self.assertEqual(
                sync_matrix_delta.sanitize_entry_path("file:///C:/Users/alice/docs/uri_paper.pdf", keep_abs_paths=True),
                "file:///C:/Users/alice/docs/uri_paper.pdf",
            )
            self.assertEqual(
                sync_matrix_delta.sanitize_entry_path("file:/C:/Users/alice/single_slash.pdf", keep_abs_paths=True),
                "file:/C:/Users/alice/single_slash.pdf",
            )

    def test_legacy_matrix_abs_paths_scrubbed_on_resync(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            matrix_csv = tmp_dir / "matrix_index.csv"
            # Seed legacy matrix containing pre-existing Windows path and file:// URI
            seed_rows = [
                {
                    **{k: "" for k in sync_matrix_delta.MATRIX_FIELDS},
                    "paper_id": "legacy_1",
                    "title_key": "legacywinpaper",
                    "original_title": "Legacy Win Paper",
                    "year": "2023",
                    "doi_or_id": "10.1000/l1",
                    "entry_path": r"C:\Users\alice\docs\legacy.pdf",
                    "archive_status": "archived_pdf",
                    "reading_depth": "L1",
                    "is_core": "1",
                },
                {
                    **{k: "" for k in sync_matrix_delta.MATRIX_FIELDS},
                    "paper_id": "legacy_2",
                    "title_key": "legacyuripaper",
                    "original_title": "Legacy URI Paper",
                    "year": "2024",
                    "doi_or_id": "10.1000/l2",
                    "entry_path": "file:///Users/alice/Zotero/old.pdf",
                    "archive_status": "archived_pdf",
                    "reading_depth": "L0",
                    "is_core": "0",
                },
            ]
            with matrix_csv.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=sync_matrix_delta.MATRIX_FIELDS)
                w.writeheader()
                w.writerows(seed_rows)

            # Re-sync ONLY a new paper (untouched legacy rows must STILL get scrubbed!)
            new_rec = [{"paper_id": "fresh_3", "original_title": "Brand New Paper", "year": "2025", "doi_or_id": "10.1000/n3"}]
            stats = sync_matrix_delta.sync_matrix(new_rec, matrix_csv)
            self.assertEqual(stats["total"], 3)
            self.assertEqual(stats["added"], 1)
            self.assertEqual(stats["updated"], 2)

            with matrix_csv.open("r", encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(rows[0]["entry_path"], "legacy.pdf")
            self.assertEqual(rows[1]["entry_path"], "old.pdf")
            self.assertEqual(rows[0]["reading_depth"], "L1")
            self.assertEqual(rows[0]["is_core"], "1")

    def test_same_title_different_dois_not_merged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            matrix_csv = tmp_dir / "matrix_index.csv"
            recs = [
                {
                    "paper_id": "bib_v1",
                    "original_title": "Identical Title Study",
                    "year": "2024",
                    "doi_or_id": "10.1000/v1",
                },
                {
                    "paper_id": "bib_v2",
                    "original_title": "Identical Title Study",
                    "year": "2025",
                    "doi_or_id": "10.1000/v2",
                },
            ]
            stats = sync_matrix_delta.sync_matrix(recs, matrix_csv)
            self.assertEqual(stats["total"], 2)
            self.assertEqual(stats["added"], 2)

            # Verify ingest_paper also keeps identical titles with conflicting DOIs separate
            lib_dir = tmp_dir / "library"
            idx_path = lib_dir / "library_index.json"
            lib_dir.mkdir()
            pdf_a = make_fake_pdf(tmp_dir / "v1.pdf", size=12000)
            pdf_b = tmp_dir / "v2.pdf"
            pdf_b.write_bytes(b"%PDF-1.4\n% second distinct paper " + b"2" * 12000)
            r1 = ingest_paper.ingest_single_pdf(lib_dir, idx_path, pdf_a, doi="10.1000/v1", title="Identical Title Study")
            r2 = ingest_paper.ingest_single_pdf(lib_dir, idx_path, pdf_b, doi="10.1000/v2", title="Identical Title Study")
            self.assertEqual(r1["status"], "added_new")
            self.assertEqual(r2["status"], "added_new")
            self.assertEqual(len(ingest_paper.load_index(idx_path)), 2)

    def test_sync_matrix_preserves_custom_user_columns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            matrix_csv = tmp_dir / "matrix_index.csv"
            rec1 = [{"paper_id": "p1", "original_title": "Base Paper", "year": "2024", "doi_or_id": "10.1000/p1"}]
            sync_matrix_delta.sync_matrix(rec1, matrix_csv)

            # Simulate user adding two custom columns
            with matrix_csv.open("r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            fieldnames = list(reader.fieldnames or []) + ["my_notes", "priority_tier"]
            rows[0]["my_notes"] = "Check ablation Section 4.2"
            rows[0]["priority_tier"] = "P0"
            with matrix_csv.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=fieldnames)
                w.writeheader()
                w.writerows(rows)

            rec2 = rec1 + [{"paper_id": "p2", "original_title": "Follow-up Paper", "year": "2025", "doi_or_id": "10.1000/p2"}]
            sync_matrix_delta.sync_matrix(rec2, matrix_csv)

            with matrix_csv.open("r", encoding="utf-8-sig", newline="") as f:
                out_reader = csv.DictReader(f)
                out_rows = list(out_reader)
            self.assertIn("my_notes", out_reader.fieldnames or [])
            self.assertIn("priority_tier", out_reader.fieldnames or [])
            self.assertEqual(len(out_rows), 2)
            self.assertEqual(out_rows[0]["my_notes"], "Check ablation Section 4.2")
            self.assertEqual(out_rows[0]["priority_tier"], "P0")
            self.assertEqual(out_rows[1]["my_notes"], "")

    def test_sync_matrix_preserves_curated_columns_and_depth(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            bib_path = tmp_dir / "refs.bib"
            bib_path.write_text(
                "@article{smith2024causal,\n"
                "  title = {Causal Conformal Forecasting Under Assay Delay},\n"
                "  year = {2024},\n"
                "  doi = {10.1000/causal-2024},\n"
                "  keywords = {forecasting, conformal}\n"
                "}\n",
                encoding="utf-8",
            )
            matrix_csv = tmp_dir / "matrix_index.csv"
            log_md = tmp_dir / "delta_sync_log.md"

            recs = sync_matrix_delta.read_bibtex_records(bib_path)
            stats1 = sync_matrix_delta.sync_matrix(recs, matrix_csv, log_md)
            self.assertEqual(stats1["added"], 1)
            self.assertTrue(log_md.exists())

            # Simulate agent curating reading_depth=L2 and research_problem
            with matrix_csv.open("r", encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            rows[0]["reading_depth"] = "L2"
            rows[0]["is_core"] = "1"
            rows[0]["research_problem"] = "How to calibrate delayed operational forecasts?"
            with matrix_csv.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=sync_matrix_delta.MATRIX_FIELDS)
                w.writeheader()
                w.writerows(rows)

            # Re-sync from L0 source (e.g. second bib entry added)
            bib_path.write_text(
                bib_path.read_text(encoding="utf-8")
                + "@inproceedings{chen2025leakage,\n"
                "  title = {Audit of Temporal Leakage in Benchmarks},\n"
                "  year = {2025},\n"
                "  doi = {10.1000/leakage-2025}\n"
                "}\n",
                encoding="utf-8",
            )
            recs2 = sync_matrix_delta.read_bibtex_records(bib_path)
            stats2 = sync_matrix_delta.sync_matrix(recs2, matrix_csv)
            self.assertEqual(stats2["total"], 2)
            self.assertEqual(stats2["added"], 1)

            with matrix_csv.open("r", encoding="utf-8-sig", newline="") as f:
                final_rows = list(csv.DictReader(f))
            self.assertEqual(final_rows[0]["reading_depth"], "L2")
            self.assertEqual(final_rows[0]["is_core"], "1")
            self.assertEqual(final_rows[0]["research_problem"], "How to calibrate delayed operational forecasts?")

    def test_zotero_csv_and_scan_dir_ignore(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            zcsv = tmp_dir / "zotero.csv"
            zcsv.write_text(
                "Title,Publication Year,DOI,Item Type,Manual Tags,File Attachments\n"
                "Identifiability in Neural ODEs,2023,10.1000/node-2023,journalArticle,ai4science,/tmp/a.pdf\n",
                encoding="utf-8",
            )
            z_recs = sync_matrix_delta.read_zotero_csv(zcsv)
            self.assertEqual(len(z_recs), 1)
            self.assertEqual(z_recs[0]["year"], "2023")
            self.assertEqual(z_recs[0]["archive_status"], "archived_pdf")

            lib = tmp_dir / "docs"
            (lib / "physics").mkdir(parents=True)
            (lib / "archive").mkdir()
            (lib / "physics" / "paper_2025.pdf").write_bytes(b"%PDF-1.4")
            (lib / "archive" / "ignored_2020.pdf").write_bytes(b"%PDF-1.4")
            s_recs = sync_matrix_delta.scan_literature_dir(lib)
            self.assertEqual(len(s_recs), 1)
            self.assertEqual(s_recs[0]["year"], "2025")


if __name__ == "__main__":
    unittest.main()
