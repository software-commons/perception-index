from unittest import TestCase

from commons_engine import DataError, Engine, UnsupportedOperation, VERSION, digest, encode
from jsonschema import ValidationError

from perception import DATA, PROFILE, SCHEMA, ROOT, build, load, project, query


class Draft(TestCase):
    def setUp(self):
        self.rows = load(DATA)
        self.profile = load(PROFILE)
        self.engine = Engine.open(ROOT / "knowledge.json", sha256=digest(encode(project())))

    def context(self, index=0):
        return {k: self.rows[index][k] for k in ["id", *self.profile["conditions"]]}

    def test_rebuild_and_discovery(self):
        self.assertEqual(VERSION, "1.1.1")
        self.assertEqual(encode(project()), (ROOT / "knowledge.json").read_bytes())
        self.assertEqual(encode(project()), encode(project()))
        self.assertEqual(set(self.engine.describe()["operations"]), {"find", "inspect", "transfer", "distinguish"})

    def test_search_back_to_input(self):
        result = query(self.engine, "find", {k: self.rows[0][k] for k in self.profile["search"]})
        self.assertEqual(result["value"]["matched"], ["alerts"])
        detail, = result["details"]
        facts = detail["value"]["facts"]
        for field, fact in facts.items():
            self.assertEqual(fact["value"], self.rows[0][field])
        self.assertIsNone(facts["threshold"]["value"])
        self.assertEqual(detail["trace"][0]["evidence"]["alerts"]["locator"], DATA + "#id=alerts")
        self.assertEqual(detail["unknown"], [{"id": "alerts", "field": "threshold"}])

    def test_each_condition(self):
        for i in range(4):
            context = self.context(i)
            self.assertTrue(query(self.engine, "transfer", context)["value"].startswith("same context "))
            for name in self.profile["conditions"]:
                proposal = context.copy()
                del proposal[name]
                value = query(self.engine, "transfer", proposal)["value"]
                self.assertTrue(value.startswith("uncertain "))
                self.assertIn(name + "=missing ", value)
                proposal[name] = "different"
                value = query(self.engine, "transfer", proposal)["value"]
                self.assertTrue(value.startswith("blocked "))
                self.assertIn(name + "=mismatch ", value)

    def test_channels_mask_and_device(self):
        for i, changes in [(3, dict(channels="visual")), (2, dict(background="quiet")),
                           (1, dict(device="keyboard L")), (1, dict(site="palm", exposure=""))]:
            self.assertTrue(query(self.engine, "transfer", self.context(i) | changes)["value"].startswith("blocked "))

    def test_task_boundaries(self):
        for row in self.rows[:4]:
            for task in self.profile["conclusions"] + ["understood", "urgency", "execution", "combined benefit"]:
                expected = "out of scope" if task not in self.profile["conclusions"] else (
                    "same task" if task == row["task"] else "different task")
                self.assertEqual(self.engine.run("distinguish", id=row["id"], conclusion=task)["value"], expected)

    def test_conflict(self):
        result = query(self.engine, "find", {k: self.rows[4][k] for k in self.profile["search"]})
        self.assertEqual(result["value"]["matched"], ["noise-a", "noise-b"])
        self.assertEqual([r["status"] for r in result["details"]], ["conflicting"] * 2)
        self.assertIsNone(query(self.engine, "transfer", self.context(4))["value"])

    def test_unsupported_and_wrong_inputs(self):
        for op in ["convert", "pool", "certify", "infer-benefit"]:
            with self.assertRaises(UnsupportedOperation):
                self.engine.run(op)
        for bad in [{"id": "alerts", "lighting": 0}, {"id": "alerts", "extra": "x"}, {}]:
            with self.assertRaises(DataError):
                query(self.engine, "transfer", bad)

    def test_measurement_boundary(self):
        for dependency in [None, "incompatible", "unqualified", "qualified"]:
            result = query(self.engine, "transfer", self.context())
            self.assertEqual(result["status"], "unqualified")
            if dependency:
                with self.assertRaises(DataError):
                    query(self.engine, "transfer", self.context() | {"measurement": dependency})
            self.assertEqual(self.engine.run("inspect", id="detent")["value"]["facts"]["threshold"]["value"],
                             "2 fixture steps")

    def test_changed_evidence(self):
        doc = project()
        doc["evidence"]["alerts"]["locator"] = "changed"
        with self.assertRaises(DataError):
            Engine(doc, sha256=self.engine.identity["sha256"])
        del doc["evidence"]["alerts"]
        with self.assertRaises(DataError):
            Engine(doc)

    def test_unavailable_outcomes(self):
        for state in ["withdrawn", "unknown", "insufficient", "inapplicable"]:
            self.rows[0]["state"] = state
            reader = Engine(build(self.rows, self.profile, load(SCHEMA)))
            self.assertIsNone(query(reader, "transfer", self.context())["value"])
            self.assertEqual(reader.run("inspect", id="alerts")["status"], "unresolved")

    def test_invalid_records(self):
        for patch in [dict(id="paired"), dict(threshold=0), dict(opposes="alerts"), dict(state="supported")]:
            with self.assertRaises((ValueError, ValidationError)):
                build([self.rows[0] | patch, *self.rows[1:]], self.profile, load(SCHEMA))

    def test_preserve_evidence_and_scope_on_addition(self):
        for patch in (dict(id="policy"), dict(id="undefined", threshold="5")):
            with self.assertRaises(ValueError):
                build([*self.rows, self.rows[0] | patch], self.profile, load(SCHEMA))
        for patch in (dict(search=["modality"]), dict(conditions=self.profile["conditions"] + ["site"])):
            with self.assertRaises(ValueError):
                build(self.rows, self.profile | patch, load(SCHEMA))

    def test_inspection_from_source(self):
        # Reconstruct each observation directly from the scenario, without snapshot hashes.
        for original in self.rows:
            key = original["id"]
            result = self.engine.run("inspect", id=key)
            record = result["value"]
            self.assertEqual(record["id"], key)
            expected = {k: v for k, v in original.items() if k not in {"id", "revision", "opposes"}}
            self.assertEqual({k: f["value"] for k, f in record["facts"].items()}, expected)
            ledger = result["trace"][0]["evidence"]
            self.assertEqual(ledger["policy"]["status"], "policy")
            for name, fact in record["facts"].items():
                ref, = fact["evidence"]
                self.assertEqual(ledger[ref]["locator"], DATA + "#id=" + key)
                self.assertEqual(ledger[ref]["revision"], str(original["revision"]))
                state = original["state"] if name in {"outcome", "threshold"} else "provisional"
                self.assertEqual(ledger[ref]["status"], state)
            peer = original["opposes"]
            self.assertEqual([(link["relation"], link["id"]) for link in record["links"]],
                             [("opposes", peer)] if peer else [])

    def test_compatible_rule_addition(self):
        doc = project()
        doc["edition"] = doc["rules"]["edition"] = "0.2.1-synthetic"
        doc["rules"]["operations"]["has-channel"] = dict(
            kind="rule", explanation="Compare the exact available channel set.",
            evidence=["policy"], inputs={"requested": "string"}, output="boolean",
            expression={"eq": [{"field": "channels"}, {"input": "requested"}]})
        reader = Engine(doc)
        self.assertIn("has-channel", reader.describe()["operations"])
        for channel in ("visual", "visual+audio"):
            result = query(reader, "has-channel", dict(id="paired", requested=channel))
            self.assertEqual(result["value"], channel == "visual+audio")
            self.assertEqual(result["status"], "unqualified")

    def test_no_active_selection_in_fixture_mode(self):
        self.assertFalse((ROOT / "sces/publication.json").exists(),
                         "Replace fixture-only CI with protected interpretation checks before selection")
        self.assertIsNone(self.engine.identity["approval"])

    def test_addition(self):
        self.rows.append(self.rows[0] | dict(id="second-panel", device="panel B"))
        self.profile["edition"] = "0.2.1-synthetic"
        reader = Engine(build(self.rows, self.profile, load(SCHEMA)))
        result = query(reader, "find", {k: self.rows[0][k] for k in self.profile["search"]})
        self.assertEqual(result["value"]["matched"], ["alerts", "second-panel"])
