import io
import json
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from praxtrace.__main__ import main
from praxtrace.case_records import digest, now, read_json, write_json


class LibraryTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.reply = self.root / "reply.md"
        self.reply.write_bytes(b"# Complete reply\r\n\r\nDetails.\r\n")
        self.case = "cases/q1/case.json"
        self.snapshot = self.root / "cases/q1/reply-R1.md"
        self.index = self.root / ".local/praxtrace-library/index.json"
        self.begin("q1")

    def run_cli(self, *args, status=0):
        stream = io.StringIO()
        argv = ["praxtrace", "library", "--root", str(self.root), *args]
        with patch.object(sys, "argv", argv), redirect_stdout(stream), redirect_stderr(io.StringIO()):
            self.assertEqual(main(), status, stream.getvalue())
        return json.loads(stream.getvalue())

    def begin(self, key, *extra):
        return self.run_cli("begin", "--id", key, "--scope", "sample",
                            "--question", "Which setting applies?", *extra)

    def close(self, *extra):
        return self.run_cli("close", "--case", self.case, "--answer", "reply.md",
                            "--summary", "Checked sample", "--method", "Trace overrides", *extra)

    def test_exact_retry_and_correction_across_roots(self):
        self.begin("q1")
        self.close("--no-review", "Editorial feedback")
        self.close("--no-review", "Editorial feedback")
        self.assertEqual(self.snapshot.read_bytes(), self.reply.read_bytes())
        self.reply.write_text("Changed")
        with self.assertRaises(SystemExit):
            self.close("--no-review", "Editorial feedback")
        self.begin("q2", "--folder", "more", "--parent", "q1", "--kind", "correction")
        self.assertEqual(self.run_cli("refresh")["entries"], 2)
        entries = {e["case_id"]: e for e in read_json(self.index)["entries"]}
        self.assertEqual(entries["q1"]["corrections"], ["q2"])
        self.assertEqual(entries["q1"]["artifacts"][0]["delivery_status"], "ready")
        self.assertEqual(entries["q2"]["relations"][0]["case_id"], "q1")
        self.assertTrue(self.index.with_suffix(".md").exists())

    def test_claim_recall_and_impact_after_change(self):
        source = self.root / "fact.txt"
        source.write_text("sample")
        claim = dict(id="C1", statement="Orchid override", scope="demo", status="supported",
                     checked_at=now(), as_of="build 1", review_note="Verified",
                     sources=[dict(path="fact.txt", sha256=digest(source))])
        write_json(self.root / "review.json", dict(schema_version=1, claims=[claim]))
        self.close("--review", "review.json")
        hit = self.run_cli("find", "Orchid")["matches"][0]
        self.assertEqual(hit["candidates"][0]["approval"], "candidate")
        self.begin("revision", "--parent", "q1", "--kind", "correction")
        page = self.index.with_suffix(".md").read_text(encoding="utf-8")
        self.assertNotIn("Orchid override", page)
        source.write_text("changed")
        self.assertFalse(self.run_cli("find", "--source", "fact.txt")["affected"][0]["valid"])
        self.assertEqual(self.run_cli("find", "Orchid")["matches"], [])
        self.begin("q2")

    def test_restore_requires_identical_bytes_and_explicit_apply(self):
        self.close("--no-review", "Formatting")
        self.snapshot.unlink()
        args = ["restore", "--case", self.case, "--artifact", "reply-R1", "--from-file", "reply.md"]
        self.run_cli(*args)
        self.assertFalse(self.snapshot.exists())
        self.assertTrue(self.run_cli("refresh")["issues"])
        self.run_cli(*args, "--apply")
        self.assertEqual(self.snapshot.read_bytes(), self.reply.read_bytes())
        self.snapshot.write_text("preserve")
        with self.assertRaises(SystemExit):
            self.run_cli(*args, "--apply")
        self.assertEqual(self.snapshot.read_text(), "preserve")
        self.snapshot.unlink()
        self.reply.write_text("wrong backup")
        with self.assertRaises(SystemExit):
            self.run_cli(*args, "--apply")
        self.assertFalse(self.snapshot.exists())

    def test_failed_review_can_retry_and_unknown_parent_is_rejected(self):
        with self.assertRaises(SystemExit):
            self.close("--review", "absent.json")
        self.assertFalse(self.snapshot.exists())
        self.close("--no-review", "Formatting")
        with self.assertRaises(SystemExit):
            self.begin("q2", "--parent", "absent")
        with self.assertRaises(SystemExit):
            self.begin("q3", "--folder", "../escape")


    def test_host_coverage_is_independent_of_delivery(self):
        self.close("--no-review", "Formatting")
        write_json(self.root / "turns.json", [
            dict(case_id="q1", sent_sha256=digest(self.reply)), dict(case_id="missing")])
        result = self.run_cli("coverage", "--turns", "turns.json", status=1)
        self.assertEqual(result["eligible"], 2)
        self.assertEqual(result["registered"], 1)
        self.assertEqual(result["matching_sent_hash"], 1)
        self.assertEqual(result["gaps"][0]["case_id"], "missing")
        self.assertEqual(read_json(self.root / self.case)["artifacts"][0]["delivery_status"], "ready")

    def test_malformed_neighbor_does_not_block_current_case(self):
        write_json(self.root / "cases/old/case.json", dict(case_id="old", relations=7))
        self.assertGreater(self.close("--no-review", "Formatting")["issues"], 0)

    def test_linked_turn_recalls_parent_and_decisions(self):
        self.close("--no-review", "Editorial")
        self.begin("q2", "--parent", "q1", "--kind", "correction")
        result = self.begin("q3", "--parent", "q1", "--kind", "decision", "--query", "unrelatedword")
        self.assertEqual(result["prior"][0]["corrections"], ["q2"])
        hits = self.run_cli("find", "setting")["matches"]
        parent = next(row for row in hits if row["case_id"] == "q1")
        self.assertEqual(parent["decisions"], ["q3"])
        self.assertTrue(parent["review_reasons"])

    def test_locate_matches_bytes_without_writing(self):
        self.close("--no-review", "Editorial")
        self.snapshot.unlink()
        backup = self.root / "backup"
        backup.mkdir()
        (backup / "renamed").write_bytes(self.reply.read_bytes())
        (backup / "reply-R1.md").write_text("wrong")
        before = self.index.read_bytes()
        result = self.run_cli("locate", "--scan", "cases", "--backup", "backup")
        self.assertEqual(result["recoverable"], 1)
        self.assertEqual(result["missing"][0]["copies"], ["backup/renamed"])
        self.assertFalse(self.snapshot.exists())
        self.assertEqual(before, self.index.read_bytes())
