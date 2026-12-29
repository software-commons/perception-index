"""Compare the installed reader and executable clients with frozen expectations."""
import json
import subprocess
import tempfile
from pathlib import Path
from shutil import copyfile
import sys
from unittest import TestCase

from commons_engine import DataError, Engine, encode, parse
from perception import ROOT, build, load, DATA, PROFILE, SCHEMA


ORACLE = load("research/expected-transfer.json")
FIELDS = ORACLE["fields"]


def proposal(row):
    return dict(id=row["id"], **{k: row["facts"][k]["value"] for k in FIELDS})


def run_cli(script, batch):
    result = subprocess.run([sys.executable, "-B", str(ROOT / script), "transfer", "--jsonl"],
                            input=b"".join(encode(x) for x in batch),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise AssertionError(result.stderr.decode(errors="replace"))
    return [parse(line) for line in result.stdout.splitlines()]


def expected(missing, changed=None):
    verdict = "blocked" if changed else "uncertain" if missing else "same context"
    return verdict + " " + "".join(
        k + "=" + ("missing" if k in missing else "mismatch" if k == changed else "match") + " "
        for k in FIELDS)


class Transfer(TestCase):
    def test_matrix(self):
        for name, path, script in [("study", "research/reports.json", "observations.py"),
                                   ("synthetic", "knowledge.json", "perception.py")]:
            reader = Engine(load(path))
            answers = ORACLE[name]
            self.assertEqual(set(answers["records"]), {r["id"] for r in load(path)["records"]})
            raw, cli, review, known = [], [], 0, 0
            for row in load(path)["records"]:
                a = proposal(row)
                target = answers["records"][row["id"]]
                missing = set(target["missing"])
                self.assertEqual(set(target["inapplicable"]), {k for k in FIELDS if a[k] == "n/a"})
                conflict = target["self_verdict"] == "unavailable"
                own = None if conflict else expected(missing)
                self.assertEqual(target["self_verdict"], "unavailable" if conflict else own.split(" modality=")[0])
                raw.append((a, own))
                for key in FIELDS:
                    if a[key] in (None, "", "unknown"):
                        continue
                    review += 1
                    absent = None if conflict else expected(missing | {key})
                    for token in ("", "unknown", " "):
                        raw.append((a | {key: token}, absent))
                    cli.append(({k: v for k, v in a.items() if k != key}, absent))
                    if not conflict and key not in missing:
                        known += 1
                        other = "device" if key != "device" else "lighting"
                        raw.append((a | {key: "new condition", other: ""}, expected(missing | {other}, key)))
            self.assertEqual(review, answers["counts"]["review_slots"])
            self.assertEqual(known, answers["counts"]["comparable_slots"])
            for a, value in raw:
                result = reader.run("transfer", **a)
                self.assertEqual(result["value"], value, a)
                self.assertEqual(result["status"], "conflicting" if value is None else "unqualified")
            batch = raw + cli
            outputs = run_cli(script, [a for a, _ in batch])
            for (a, value), result in zip(batch, outputs, strict=True):
                self.assertEqual(result["value"], value, a)
                self.assertEqual(result["status"], "conflicting" if value is None else "unqualified")

    def test_edges(self):
        for path, key, script in [("research/reports.json", "letter-spacing", "observations.py"),
                                  ("knowledge.json", "alerts", "perception.py")]:
            reader = Engine(load(path))
            a = proposal(reader.run("inspect", id=key)["value"])
            batch = []
            for text in ["  ", "\t\n", "\u00a0\u2003 ", "UNKNOWN", " unknown ", "Unknown. Hands hidden.",
                         " bright", "bright "]:
                batch.append((a | {"lighting": text}, expected({"lighting"})))
            batch.extend([(a | {"lighting": "n/a"}, expected(set(), "lighting")),
                          (a | {"device": "changed", "lighting": "unknown"}, expected({"lighting"}, "device")),
                          (a | {"lighting": "*"}, "invalid input lighting=invalid "),
                          (a | {"lighting": "a\0b"}, "invalid input lighting=invalid ")])
            for inputs, value in batch:
                self.assertEqual(reader.run("transfer", **inputs)["value"], value)
            self.assertEqual([r["value"] for r in run_cli(script, [b[0] for b in batch])],
                             [b[1] for b in batch])
            for bad in [None, 1, False, {}, []]:
                with self.assertRaises(DataError):
                    reader.run("transfer", **(a | {"lighting": bad}))
            with self.assertRaises(DataError):
                reader.run("transfer", **{k: v for k, v in a.items() if k != "lighting"})
            with self.assertRaises(DataError):
                reader.run("transfer", **a, extra="")
            proc = subprocess.run([sys.executable, "-B", str(ROOT / script), "transfer",
                                   json.dumps(a | {"lighting": None})], capture_output=True)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(b"lighting", proc.stderr)

    def test_unavailable(self):
        for state in ("withdrawn", "unknown", "insufficient"):
            rows = load(DATA)
            rows[0]["state"] = state
            reader = Engine(build(rows, load(PROFILE), load(SCHEMA)))
            a = {k: rows[0][k] for k in ["id", *FIELDS]}
            result = reader.run("transfer", **(a | {"lighting": "unknown", "device": "other"}))
            self.assertIsNone(result["value"])
            self.assertEqual(result["status"], "unresolved")
            self.assertEqual(result["trace"][0]["evidence"][a["id"]]["status"], state)
            if state == "withdrawn":
                # Exercise the real CLI against a private withdrawn synthetic edition.
                with tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    for rel in ("perception.py", SCHEMA, PROFILE):
                        (root / rel).parent.mkdir(parents=True, exist_ok=True)
                        copyfile(ROOT / rel, root / rel)
                    (root / DATA).write_bytes(encode(rows))
                    (root / "knowledge.json").write_bytes(encode(build(rows, load(PROFILE), load(SCHEMA))))
                    output, = run_cli(root / "perception.py", [a | {"lighting": "unknown"}])
                    self.assertEqual(output["status"], "unresolved")
                    self.assertIsNone(output["value"])
                    self.assertEqual(output["trace"][0]["evidence"][a["id"]]["status"], "withdrawn")
        for token in ("*", " padded", "embedded\0nul"):
            rows = load(DATA)
            rows[0]["lighting"] = token
            with self.assertRaises(ValueError):
                build(rows, load(PROFILE), load(SCHEMA))

    def test_tasks(self):
        reader = Engine(load("research/reports.json"))
        methods = load("research/methods4.json")["records"]
        rows = {r["id"] for r in load("research/reports.json")["records"]
                if r["facts"]["area"]["value"] == "P5"}
        self.assertEqual(rows, {item["id"] for item in methods})
        events = load("research/acquisition.json")
        review = {v["id"]: v for v in load("research/p5-review.json")["records"]}
        self.assertEqual(rows, set(review))
        for item in methods:
            peer = review[item["id"]]
            self.assertNotEqual(peer["execution"], item["execution"])
            self.assertNotEqual(peer["capture"], item["capture"])
            self.assertEqual(peer["sha256"], item["sha256"])
            self.assertEqual(peer["predicate"], item["predicate"])
            self.assertEqual(peer["verdict"], "supported")
            self.assertEqual(events[item["acquisition"]]["sha256"], item["sha256"])
            key, task = item["id"], item["predicate"]
            a = proposal(reader.run("inspect", id=key)["value"])
            self.assertEqual(a["task"], task)
            for choice in ("integration", "discrimination"):
                result = reader.run("find", modality=a["modality"], task=choice,
                                    population="*", setting="*")["value"]
                self.assertEqual(key in result["matched"], choice == task)
                self.assertEqual(reader.run("distinguish", id=key, conclusion=choice)["value"],
                                 "same task" if choice == task else "different task")
                reason = "task=match " if choice == task else "task=mismatch "
                self.assertIn(reason, reader.run("transfer", **(a | {"task": choice}))["value"])
            self.assertEqual(reader.run("distinguish", id=key, conclusion="fusion")["value"], "out of scope")
