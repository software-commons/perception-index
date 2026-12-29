import json
import shutil
import tempfile
from collections import Counter
from pathlib import Path
from unittest import TestCase

from commons_engine import DataError, Engine, encode, parse
from observations import ROOT, INDEX, project
from perception import query


class StudyReports(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = project()
        cls.reader = Engine(cls.doc)

    def test_deterministic(self):
        self.assertEqual(encode(project()), (ROOT / INDEX).read_bytes())
        self.assertEqual(encode(self.doc), encode(project()))
        self.assertIsNone(self.reader.identity["approval"])

    def test_each_report(self):
        ops = self.reader.describe()["operations"]
        for row in self.doc["records"]:
            key = row["id"]
            with self.subTest(report=key):
                facts = {k: f["value"] for k, f in row["facts"].items()}
                result = query(self.reader, "find", {k: facts[k] for k in ops["find"]["inputs"]})
                self.assertIn(key, result["value"]["matched"])
                view = next(r for r in result["details"] if r["value"]["id"] == key)
                self.assertIn(view["status"], {"unqualified", "unresolved"})
                self.assertTrue(facts["locator"].startswith("https://"))
                self.assertEqual(len(facts["captured"]), 64)
                self.assertTrue(facts["passage"])
                self.assertTrue(facts["limitations"])
                proposal = {k: facts[k] for k in ops["transfer"]["inputs"] if k != "id"}
                proposal["id"] = key
                verdict = query(self.reader, "transfer", proposal)["value"]
                missing = parse((ROOT / "schemas/domain/report-1.json").read_bytes())["missing"]
                unavailable = any(v == "unknown" or v in missing.get(k, []) for k, v in proposal.items())
                self.assertTrue(verdict.startswith("uncertain " if unavailable else "same context "))
                proposal["device"] = "unverified replacement"
                self.assertIn("device=mismatch", query(self.reader, "transfer", proposal)["value"])
                for what in ("execution", "urgent", "comprehension", "combined benefit"):
                    self.assertEqual(self.reader.run("distinguish", id=key, conclusion=what)["value"], "out of scope")

    def test_discover_by_modality(self):
        result = query(self.reader, "find", dict(modality="touch", task="*", setting="*", population="*"))
        self.assertIn("flutter-ten-five", result["value"]["matched"])
        self.assertNotIn("maze-alarm", result["value"]["matched"])
        row = self.reader.run("inspect", id="pmid-42980358")["value"]
        self.assertEqual(row["id"], "letter-spacing")

    def test_unknown_background(self):
        keys = self.reader.describe()["operations"]["transfer"]["inputs"].keys() - {"id"}
        facts = self.reader.run("inspect", id="molds-elevation")["value"]["facts"]
        proposal = {k: facts[k]["value"] for k in keys}
        self.assertEqual(proposal["background"], "Ambient noise unknown.")
        for background in (proposal["background"], "Quiet"):
            proposal["background"] = background
            result = self.reader.run("transfer", id="molds-elevation", **proposal)["value"]
            self.assertTrue(result.startswith("uncertain "))
            self.assertIn("background=missing", result)
        # The location cue is known even though feedback about correctness is unspecified.
        facts = self.reader.run("inspect", id="letter-spacing")["value"]["facts"]
        proposal = {k: facts[k]["value"] for k in keys}
        self.assertIn("response feedback unknown", proposal["feedback"])
        result = self.reader.run("transfer", id="letter-spacing", **proposal)["value"]
        self.assertIn("feedback=match", result)

    def test_lighting(self):
        facts = self.reader.run("inspect", id="letter-spacing")["value"]["facts"]
        keys = self.reader.describe()["operations"]["transfer"]["inputs"].keys() - {"id", "lighting"}
        result = query(self.reader, "transfer", dict(id="letter-spacing", **{k: facts[k]["value"] for k in keys}))
        self.assertTrue(result["value"].startswith("uncertain "))
        self.assertIn("lighting=missing", result["value"])

    def test_mutation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("sces", "schemas", "fixtures", "registry"):
                shutil.copytree(ROOT / name, root / name)
            for rel in ("records/claim/flashbeep-window--1.json", "records/claim/letter-spacing--1.json", "artifacts/group-early-inspection.jsonl",
                        "records/disposition/status-letter-spacing--2.json"):
                path = root / "sces" / rel
                self.assertEqual(path.exists(), not rel.endswith("--2.json"))
                original = path.read_bytes() if path.exists() else b""
                path.write_bytes(original + b" ")
                with self.assertRaises(ValueError):
                    project(root)
                path.write_bytes(original)

    def test_search_reconciliation(self):
        queries = json.loads((ROOT / "research/search.json").read_bytes())
        coverage = json.loads((ROOT / "registry/coverage/current.json").read_bytes())
        candidates = [parse(b) for b in (ROOT / "registry/candidates/pi-01.jsonl").read_bytes().splitlines()]
        events = json.loads((ROOT / "research/acquisition.json").read_bytes())
        self.assertEqual(len(queries), 50)
        selected = set()
        for tag, result in queries.items():
            dates = result["rank_window"]
            order = sorted(dates, key=lambda k: (dates[k], int(k)), reverse=True)
            self.assertEqual(result["pmids"], order[:10])
            self.assertEqual(len(result["pmids"]), min(result["total"], 10))
            self.assertIn("2026/12/28", result["query"])
            selected.update(result["pmids"])
        self.assertEqual(coverage["slots"], sum(len(r["pmids"]) for r in queries.values()))
        self.assertEqual(len(candidates), len(selected))
        self.assertEqual(selected, {r["pmid"] for r in candidates})
        self.assertEqual(len(candidates), len({r["doi"] or r["pmid"] for r in candidates}))
        self.assertEqual(coverage["unique"], len(candidates))
        self.assertEqual(coverage["screen"], dict(Counter(r["status"] for r in candidates)))
        alternatives = parse((ROOT / "research/access-review.json").read_bytes())["alternatives"]
        selected_claims = {k for r in candidates if r["status"] == "included"
                           for k in [r["claim"], *r["related_claims"]]}
        self.assertEqual(selected_claims | {alt["claim"] for alt in alternatives.values()},
                         {r["id"] for r in self.doc["records"]})
        for item in candidates:
            self.assertTrue(item["reason"])
            self.assertIn(item["citation"], events)
            self.assertIn(item["summary"], events)
            for key in filter(None, [item["claim"], *item["related_claims"]]):
                row = self.reader.run("inspect", id=key)["value"]
                self.assertEqual(row["facts"]["captured"]["value"], events[item["full_text"]]["sha256"])
            self.assertEqual(item["query_ids"], [t for t in queries if item["pmid"] in queries[t]["pmids"]])
        for area, totals in coverage["areas"].items():
            subset = [r for r in candidates if any(q.startswith(area) for q in r["query_ids"])]
            self.assertEqual(totals["screen"], dict(Counter(r["status"] for r in subset)))
            self.assertEqual(totals["total"], len(subset))

    def test_study_measurement_boundary(self):
        row = self.reader.run("inspect", id="finger-pulse")["value"]
        self.assertIn("five percentage points", row["facts"]["criterion"]["value"])
        self.assertIn("1.5 s", row["facts"]["criterion"]["value"])
        inputs = {k: row["facts"][k]["value"]
                  for k in self.reader.describe()["operations"]["transfer"]["inputs"] if k != "id"}
        proposal = dict(inputs, id="finger-pulse")
        for dependency in ("incompatible", "unqualified", "qualified"):
            with self.assertRaises(DataError):
                query(self.reader, "transfer", dict(proposal, measurement=dependency))
        result = query(self.reader, "transfer", proposal)
        self.assertEqual(result["status"], "unqualified")
        self.assertIn("lighting=missing", result["value"])
        self.assertIn("feedback=missing", result["value"])
        self.assertEqual(self.reader.run("inspect", id="psyarxiv-h8dsg-v1")["value"]["id"], "flanker-spacing")
