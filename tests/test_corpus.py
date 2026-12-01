"""The promises this corpus makes, as executable checks.

Run with `make test` or `python3 -m unittest discover -s tests`.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build  # noqa: E402
import corpuslib as lib  # noqa: E402


def read_blocks(path: Path, language: str = "text"):
    text = path.read_text(encoding="utf-8")
    return re.findall(r"```" + language + r"\n(.*?)```", text, re.S)


class CorpusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs, cls.findings, cls.stats = build.generate(ROOT)
        cls.instruments = lib.load_instruments(ROOT)

    # F1-F5, F7, F8, F11 ---------------------------------------------------
    def test_every_check_passes(self):
        self.assertEqual([], self.findings.errors)
        names = {check["check"] for check in self.findings.checks}
        for expected in (
            "schema",
            "instrument identifiers are unique",
            "relations resolve and are reciprocal",
            "records are internally consistent",
            "acquisitions match the files they describe",
            "units are exact slices with valid locators and anchors",
        ):
            self.assertIn(expected, names)
        self.assertTrue(all(check["ok"] for check in self.findings.checks))

    # F9 -------------------------------------------------------------------
    def test_generated_files_match_the_tree(self):
        stale = []
        for path, content in self.outputs.items():
            current = path.read_text(encoding="utf-8") if path.exists() else None
            if current != content:
                stale.append(str(path.relative_to(ROOT)))
        self.assertEqual([], stale, "run `make build`")

    # F1 -------------------------------------------------------------------
    def test_units_are_slices_and_open_the_page(self):
        seen = set()
        for record in self.instruments:
            for version in record["versions"]:
                text, page_map = lib.read_version(ROOT, record, version)
                units = [json.loads(line) for line in
                         lib.units_path(ROOT, record, version).read_text(encoding="utf-8").splitlines()
                         if line.strip()]
                self.assertTrue(units, record["id"])
                pages = {span["page"] for span in page_map["pages"]}
                for unit in units:
                    self.assertEqual(text[unit["char_start"]:unit["char_end"]], unit["text"])
                    self.assertIn(unit["locator"]["pdf_page"], pages)
                    self.assertIn(unit["locator"]["pdf_page_end"], pages)
                    self.assertTrue(unit["locator"]["url"].endswith(f"#page={unit['locator']['pdf_page']}"))
                    self.assertTrue(unit["locator"]["url"].startswith(unit["source_url"]))
                    self.assertLessEqual(unit["locator"]["pdf_page"], unit["locator"]["pdf_page_end"])
                    self.assertNotIn(unit["unit_id"], seen)
                    seen.add(unit["unit_id"])

    # F8 -------------------------------------------------------------------
    def test_gaps_are_declared_with_a_reason(self):
        for record in self.instruments:
            self.assertGreaterEqual(len(record["gaps"]), 1, record["id"])
            for gap in record["gaps"]:
                self.assertGreater(len(gap.strip()), 20, record["id"])
            for version in record["versions"]:
                self.assertTrue(version["extraction"]["note"].strip(), record["id"])
                self.assertIn("authenticity", version)

    # F7 -------------------------------------------------------------------
    def test_entry_into_force_is_two_questions(self):
        for record in self.instruments:
            entry = record["entry_into_force"]
            self.assertIn("general", entry)
            self.assertIn("per_party", entry)
            self.assertIn("captured", entry["per_party"])
            if record["status"] == "in_force":
                self.assertTrue(entry["general"]["date"], record["id"])
            if record["status"] == "not_in_force":
                self.assertIsNone(entry["general"]["date"], record["id"])

    # F10 ------------------------------------------------------------------
    def test_examples_match_the_cli(self):
        blocks = read_blocks(ROOT / "EXAMPLES.md", "text")
        self.assertGreaterEqual(len(blocks), 4)
        citations = [blocks[i] for i in range(0, len(blocks), 2)]
        for spec, recorded in zip(build.EXAMPLE_UNITS, citations):
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "cite.py"),
                 spec["instrument"], "--label", spec["label"]],
                capture_output=True, text=True, check=True, cwd=ROOT)
            printed = result.stdout.split("\n\n")[0].strip("\n")
            self.assertEqual(recorded.strip("\n"), printed,
                             f"{spec['command']} no longer matches EXAMPLES.md")

    # F12 ------------------------------------------------------------------
    def test_the_build_is_byte_identical(self):
        first, _, _ = build.generate(ROOT)
        second, _, _ = build.generate(ROOT)
        self.assertEqual({str(k): v for k, v in first.items()},
                         {str(k): v for k, v in second.items()})

    def test_a_copy_elsewhere_builds_the_same_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "corpus-copy"
            for name in ("catalog", "corpus", "schema", "sources", "tools"):
                shutil.copytree(ROOT / name, copy / name,
                                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            other, findings, _ = build.generate(copy)
            self.assertEqual([], findings.errors)
            for path, content in self.outputs.items():
                relative = path.relative_to(ROOT)
                self.assertEqual(content, other[copy / relative], relative.as_posix())

    def test_no_machine_trace_in_generated_files(self):
        for path, content in self.outputs.items():
            self.assertNotIn(str(ROOT), content, path.name)
            self.assertNotIn("/workspace/", content, path.name)
            self.assertNotIn("/home/", content, path.name)

    # F11 ------------------------------------------------------------------
    def test_third_party_rights_are_recorded(self):
        acquisitions = lib.load_acquisitions(ROOT)
        self.assertTrue(acquisitions)
        for entry in acquisitions:
            self.assertTrue(entry["rights_note"].strip())
            self.assertIn(entry["rights_status"],
                          {"public_official_text", "reuse_permitted", "open_licence",
                           "restricted", "unknown"})

    # Documentation --------------------------------------------------------
    def test_readme_documents_the_consultation_path(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for needle in ("INDEX.md", "views/", "build/units.jsonl", "tools/cite.py",
                       "make check", "make build", "make test"):
            self.assertIn(needle, readme)

    def test_akoma_ntoso_is_kept_as_an_option(self):
        document = (ROOT / "docs" / "akoma-ntoso.md").read_text(encoding="utf-8")
        self.assertIn("eId", document)
        self.assertIn("<article", document)


if __name__ == "__main__":
    unittest.main()
