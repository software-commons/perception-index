"""Build and query a Perception Index draft using Commons Engine."""
import argparse
from pathlib import Path

from commons_engine import Engine, VERSION, digest, encode, parse
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
SCHEMA = "schemas/domain/scenario-1.json"
DATA = "fixtures/scenarios.json"
PROFILE = "fixtures/profile.json"


def load(name):
    return parse((ROOT / name).read_bytes())


def literal(value):
    return {"const": value}


def match(key):
    return {"eq": [{"input": key}, {"field": key}]}


def choose(test, yes, no):
    return {"if": [test, yes, no]}


def operations(profile, *, reported=False, missing_values=None):
    def op(kind, explanation, **options):
        return dict(kind=kind, explanation=explanation, evidence=["policy"], **options)

    description = "Inspect original study conditions" if reported else "Inspect original synthetic conditions"
    search = profile["search"]
    conditions = profile["conditions"]
    filters = [match(k) for k in search]
    explanation = "Exact metadata matches only. Inspect each id before use."
    if reported:
        filters = [{"any": [match(k), {"eq": [{"input": k}, literal("*")]}]} for k in search]
        explanation = "Exact study metadata or explicit * for any value. Inspect conditions and limitations."
    checks, gaps, differences = [], [], []
    for key in conditions:
        missing = {"eq": [{"input": key}, literal("")]}
        if reported:
            missing = {"any": [missing, {"contains": [
                literal(["unknown", *missing_values.get(key, [])]), {"field": key}]}]}
        gaps.append(missing)
        differences.append({"not": [{"any": [missing, match(key)]}]})
        checks.append(choose(missing, literal(key + "=missing "),
                             choose(match(key), literal(key + "=match "), literal(key + "=mismatch "))))
    verdict = choose({"any": differences}, literal("blocked "),
                     choose({"any": gaps}, literal("uncertain "), literal("same context ")))
    # Reading the outcome propagates disputed or unavailable evidence into decisions.
    available = {"eq": [{"field": "outcome"}, {"field": "outcome"}]}
    requested = {"input": "conclusion"}
    allowed = {"contains": [literal(profile["conclusions"]), requested]}
    return {
        "inspect": op("get", description + " and evidence, including unresolved facts."),
        "find": op("filter", explanation,
                   inputs=dict.fromkeys(search, "string"), expression={"all": filters}),
        "transfer": op("rule", "Missing conditions leave transfer uncertain. Any mismatch blocks transfer. "
                       "All matches mean context equality only.", inputs=dict.fromkeys(conditions, "string"),
                       output="string", expression=choose(available, {"concat": [verdict, *checks]}, literal("unavailable"))),
        "distinguish": op("rule", "Only the recorded sensory task applies. No comprehension, urgency, "
                          "execution or combined benefit follows.", inputs={"conclusion": "string"},
                          output="string", expression=choose(allowed, choose(available,
                          choose({"eq": [requested, {"field": "task"}]}, literal("same task"),
                                 literal("different task")), literal("unavailable")), literal("out of scope")))
    }


def build(rows, profile, schema):
    Draft202012Validator(schema).validate(rows)
    edition = profile["edition"]
    conditions = profile["conditions"]
    expected = set(schema["items"]["properties"]) - {
        "id", "revision", "definition", "threshold", "opposes", "limitations", "outcome", "state"}
    if (set(conditions) != expected or len(conditions) != len(expected)
            or profile["search"] != ["modality", "task", "population", "setting"]
            or profile["conclusions"] != schema["items"]["properties"]["task"]["enum"]):
        raise ValueError("profile differs from domain contract")
    by_id = {r["id"]: r for r in rows}
    if len(by_id) != len(rows):
        raise ValueError("duplicate scenario")
    ledger = {"policy": dict(status="policy", revision=edition, locator=PROFILE)}
    records = []
    fields = dict.fromkeys(set(rows[0]) - {"opposes", "id", "revision"}, "string")
    for row in rows:
        key = row["id"]
        if key in ledger:
            raise ValueError("scenario collides with reserved evidence key")
        if row["threshold"] is not None and (
                not row["threshold"].strip() or row["definition"].strip().casefold() in {"unknown", "n/a"}):
            raise ValueError("reported thresholds require a definition")
        other = row["opposes"]
        if (other is not None) != (row["state"] == "conflicting"):
            raise ValueError("dispute requires opposition")
        if other is not None:
            peer = by_id.get(other)
            if not peer or peer["opposes"] != key or peer["outcome"] == row["outcome"]:
                raise ValueError("unpaired opposition")
        locator = DATA + "#id=" + key
        meta = key + "/context"
        ledger[meta] = dict(status="provisional", revision=str(row["revision"]), locator=locator)
        ledger[key] = dict(ledger[meta], status=row["state"])
        facts = {k: dict(value=row[k], evidence=[key if k in ("outcome", "threshold") else meta])
                 for k in fields}
        links = [dict(relation="opposes", id=other, evidence=[key, other])] if other else []
        records.append(dict(id=key, label=key, aliases=[], evidence=[meta], facts=facts, links=links))
    document = dict(contract="software-commons/1.0", dataset="perception-index-synthetic",
                    edition=edition, source=digest(encode([rows, profile, schema])),
                    requires=["filter", "get", "rule"], evidence=ledger, records=records,
                    schema=dict(id="perception/scenario", edition=edition, fields=fields),
                    rules=dict(edition=edition, operations=operations(profile)),
                    coverage=dict(scope="Fictional sensory comparisons for software testing",
                                  limitations=["No human findings or Measurement approval"],
                                  exclusions={"conversion": "No scale mapping", "pooling": "No common criterion",
                                              "certification": "No qualified instrument comparison",
                                              "ranking": "No preference basis", "composition": "No benefit inference"}))
    Engine(document)
    return document


def project():
    return build(load(DATA), load(PROFILE), load(SCHEMA))


def query(engine, operation, inputs):
    if operation == "transfer":
        conditions = engine.describe()["operations"]["transfer"]["inputs"].keys() - {"id"}
        inputs = {**dict.fromkeys(conditions, ""), **inputs}
    result = engine.run(operation, **inputs)
    if operation == "find":
        result["details"] = [engine.run("inspect", id=k) for k in result["value"]["matched"]]
    return result


def cli(builder, default_path):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation")
    parser.add_argument("inputs", nargs="?", default="{}")
    parser.add_argument("--file", type=Path, default=default_path)
    args = parser.parse_args()
    if VERSION != "1.1.1":
        parser.error("requires pinned Commons Engine 1.1.1")
    raw = encode(builder())
    if args.operation == "build":
        args.file.write_bytes(raw)
        print(digest(raw))
        return
    engine = Engine.open(args.file, sha256=digest(raw))
    if args.operation == "describe":
        result = engine.describe()
    else:
        result = query(engine, args.operation, parse(args.inputs.encode()))
    print(encode(result).decode(), end="")


if __name__ == "__main__":
    cli(project, ROOT / "knowledge.json")
