"""Synthetic argument and write boundaries for the shared CLI."""
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import TestCase

from commons_engine import DataError, Engine, parse
from perception import ROOT, project, query


class Arguments(TestCase):
    def invoke(self, *args, script="perception.py", stdin=b"", code=2):
        result = subprocess.run([sys.executable, "-B", str(ROOT / script), *args],
                                input=stdin, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        if code and not stdin:
            self.assertEqual(result.stdout, b"")
        return result

    def test_build_rejects_input_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "existing.json"
            new = Path(directory) / "absent.json"
            path.write_bytes(b"keep")
            for script in ("perception.py", "observations.py"):
                for extra in ("{}", '{"measurement":"qualified"}', "invalid"):
                    self.invoke("build", extra, "--file", path, script=script)
                    self.assertEqual(path.read_bytes(), b"keep")
                self.invoke("build", "--file", path, "--file", new, script=script)
                self.invoke("build", "--f", new, script=script)
                self.assertFalse(new.exists())
                self.assertEqual(path.read_bytes(), b"keep")

    def test_describe_and_trailing_input(self):
        description = self.invoke("describe", code=0).stdout
        self.assertIsNone(parse(description)["approval"])
        self.assertEqual(self.invoke("describe", "{ }", code=0).stdout, description)
        for text in ('{"measurement":"qualified"}', "[]", "null", "invalid", "{} {}"):
            self.invoke("describe", text)
        self.invoke("describe", "{}", "{}")
        self.invoke("inspect", '{"id":"alerts"}', "{}")
        self.invoke("transfer", "--jsonl", "--jsonl")

    def test_invalid_transfer_stops_json_lines(self):
        item = b'{"id":"alerts"}\n'
        result = self.invoke("transfer", "--jsonl", stdin=item + b'{"lighting":false}\n' + item)
        self.assertIn(b"input 2", result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 1)
        answer = parse(result.stdout)
        self.assertEqual(answer["status"], "unqualified")
        self.assertTrue(answer["value"].startswith("uncertain "))

    def test_query_rejects_bad_shapes_and_ambiguous_ids(self):
        doc = project()
        for row in doc["records"][:2]:
            row["aliases"] = ["shared"]
        engine = Engine(doc)
        for data in (None, [], {1: ""}, {"id": "alerts", "lighting": False},
                     {"id": "alerts", "measurement": "qualified"}, {"id": "shared"}):
            with self.subTest(data=data), self.assertRaises(DataError):
                query(engine, "transfer", data)
