import csv
import json
from collections import Counter
from unittest import TestCase

from jsonschema import Draft202012Validator

from observations import ROOT, project


def read(path):
    return json.loads((ROOT / path).read_bytes())


class Coverage(TestCase):
    def test_shared_study(self):
        shared = {"noise-gap", "backward-masking", "pitch-increment"}
        rows = {row["id"]: row for row in project()["records"]}
        for key in shared:
            links = rows[key]["links"]
            self.assertEqual({link["id"] for link in links if link["relation"] == "same-study"}, shared - {key})
        self.assertEqual(len({rows[k]["facts"]["captured"]["value"] for k in shared}), 1)

    def test_access(self):
        rows = [json.loads(b) for b in (ROOT / "registry/candidates/pi-01.jsonl").read_bytes().splitlines()]
        schema = read("schemas/domain/candidate-1.json")
        validator = Draft202012Validator(schema)
        for r in rows:
            validator.validate(r)
            self.assertEqual(r["status"] == "included", bool(r["claim"]))
        supplement = read("research/amendment-results.json")
        review = read("research/amendment-review.json")
        leads = supplement["decisions"]
        selected = set()
        for tag, q in supplement["queries"].items():
            self.assertEqual(q["retained"], review["rankings"][tag])
            self.assertEqual(q["retained"], q["returned"][:10])
            self.assertEqual(q["sha256"], review["sha256"]["pi01/" + tag + ".json"])
            selected.update(q["retained"])
        self.assertEqual(set(leads), selected)
        self.assertFalse(selected.intersection(r["pmid"] for r in rows))
        self.assertEqual(Counter(v["status"] for v in leads.values()), {"exclude": 7, "insufficient": 2, "access-open": 2})
        required = {r["pmid"] for r in rows if r["status"] == "access-open"}
        required.update(k for k, v in leads.items() if v["status"] == "access-open")
        with (ROOT / "research/access-needed.csv").open(encoding="utf8", newline="") as f:
            self.assertCountEqual(required, [r["pmid"] for r in csv.DictReader(f)])

    def test_retrieval_routes(self):
        events = read("research/acquisition.json")
        for name, accession in read("research/route-corrections.json")["records"].items():
            assessment = read("sces/records/verification/" + name + ".json")
            self.assertIn("eutils.ncbi.nlm.nih.gov", events[accession]["url"])
            self.assertEqual(assessment["acquisitions"][0]["sha256"], events[accession]["sha256"])
