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

    def test_access_follow_up(self):
        review = read("research/access-review.json")
        events = read("research/route-events.json")
        rows = {r["pmid"]: r for r in map(json.loads,
                (ROOT / "registry/candidates/pi-01.jsonl").read_bytes().splitlines())}
        rows.update(read("research/amendment-results.json")["decisions"])
        coverage = read("registry/coverage/current.json")
        decisions = review["decisions"]
        self.assertEqual(len(decisions), 69)
        self.assertEqual(list(decisions), [s.removeprefix("PMID:") for s in events["s2"]["request_body"]["ids"]])
        self.assertEqual({k for k, v in rows.items() if v["status"] == "access-open"},
                         {k for k, v in decisions.items() if v["decision"] == "access-open"})
        self.assertEqual(coverage["follow_up"]["remaining"],
                         sum(r["status"] == "access-open" for r in rows.values()))
        for key, entry in decisions.items():
            self.assertEqual(entry["decision"], rows[key]["status"])
            self.assertIn(key, events[entry["europe_pmc"]]["url"])
            self.assertTrue(entry["title_query"])
            for event in entry["event_keys"]:
                self.assertIn(event, events)
        for source in read("research/comparator-review.json")["sources"]:
            self.assertEqual(events[source["source"].split("/")[-1]]["sha256"], source["sha256"])
        for area in coverage["areas"].values():
            self.assertEqual(area["state"], "access-limited")
        doc = project()
        self.assertEqual(coverage["follow_up"]["reports"], len(doc["records"]))
        for key, alt in review["alternatives"].items():
            self.assertEqual(rows[key]["status"], "access-open")
            record, = [r for r in doc["records"] if r["id"] == alt["claim"]]
            self.assertNotIn("pmid-" + key, record["aliases"])
            self.assertIn(alt["edition"], record["facts"]["edition"]["value"])
            self.assertEqual(events[alt["event"]]["sha256"], record["facts"]["captured"]["value"])
