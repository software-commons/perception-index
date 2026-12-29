"""Export unqualified study reports from the SCES registry."""

from commons_engine import Engine, digest, encode, parse
from perception import ROOT, operations, cli, validate_context

EDITION = "0.4.0-draft"
INDEX = "research/reports.json"
CONTRACT = "schemas/domain/report-1.json"


def project(root=ROOT):
    inputs = {}
    if (root / "sces/publication.json").exists():
        raise ValueError("active selection requires a new protected exporter")

    def raw(rel):
        if any(part in ("..", "") or ":" in part or chr(92) in part for part in rel.split("/")):
            raise ValueError("nonlocal registry path")
        data = (root / rel).read_bytes()
        inputs[rel] = digest(data)
        return data

    def record(ref):
        name = "sces/records/{kind}/{id}--{revision}.json".format(**ref)
        row = parse(raw(name))
        if any(row[k] != ref[k] for k in ("kind", "id", "revision")):
            raise ValueError("wrong record identity")
        return row, name

    def lookup(kind, key, revision=1):
        return record(dict(kind=kind, id=key, revision=revision))

    # Only reviewed revisions are projected. Never silently follow a successor.
    records = root / "sces/records"
    contract = parse(raw(CONTRACT))
    reports = parse(raw("registry/reports.json"))
    changes = parse(raw("registry/reclassifications.json"))
    if any(reports.get(key) != 2 for key in changes):
        raise ValueError("unselected reclassification")
    expected = {"status-" + key + "--1.json" for key in reports}
    expected.update("status-" + key + "-r2--1.json" for key, rev in reports.items() if rev == 2)
    expected.update("status-" + key + "--2.json" for key in changes)
    if {p.name for p in (records / "disposition").glob("*.json")} != expected:
        raise ValueError("unexpected disposition history")
    if any((root / "sces/advisories").glob("*.json")):
        raise ValueError("reassess withdrawal before projecting")
    profile = parse(raw("fixtures/profile.json"))
    if (profile["missing"] != contract["missing"] or set(profile["conditions"]) != set(contract["fields"]) - {
            "area", "threshold", "definition", "statement", "outcome", "title", "edition", "rights",
            "locator", "passage", "captured", "limitations", "reported-modality"}
            or profile["search"] != ["modality", "task", "population", "setting"]
            or profile["conclusions"] != ["discrimination", "detection", "integration", "localization"]):
        raise ValueError("profile differs from report contract")
    ledger = {"policy": dict(status="policy", revision=EDITION, locator=CONTRACT)}
    rows = []
    for key, revision in reports.items():
        if revision not in (1, 2) or type(revision) is not int:
            raise ValueError("unsupported history")
        suffix = "-r2" if revision == 2 else ""
        if suffix:
            prior, _ = lookup("disposition", "status-" + key)
            if key in changes:
                before, old_path = lookup("claim", key)
                after, new_path = lookup("claim", key, revision)
                change = changes[key]
                event, _ = lookup("disposition", "status-" + key, 2)
                if (event["target"] != prior["target"] or event["evidence"] != "superseded"
                        or event["successor"] != dict(kind="claim", id=key, revision=2)
                        or event["replaces"] != dict(kind="disposition", id=prior["id"], revision=1)):
                    raise ValueError("incomplete supersession")
                if (prior["target"] != dict(kind="claim", id=key, revision=1)
                        or prior["verification"] != "independently-reviewed"
                        or prior["evidence"] != "supported" or not change["reason"].strip()
                        or inputs[old_path] != change["previous"] or inputs[new_path] != change["current"]
                        or before["predicate"] == after["predicate"]
                        or dict(before, predicate=after["predicate"], revision=revision) != after):
                    raise ValueError("unverified task reclassification")
            elif prior["verification"] != "review-failed":
                raise ValueError("recheck prior disposition")
        claim, filename = lookup("claim", key, revision)
        edge, _ = lookup("dependency", "report-" + key, revision)
        status, _ = lookup("disposition", "status-" + key + suffix)
        target = dict(kind="claim", id=key, revision=revision)
        entity = parse(raw(f"registry/entities/{key[:2]}/experiment-{key}.json"))
        if entity["claim"] != target or entity["id"] != claim["subject"]:
            raise ValueError("wrong experiment")
        if (status["target"] != target or edge["claim"] != target or edge["relation"] != "support"
                or status["evidence"] != "supported" or status["verification"] != "independently-reviewed"):
            raise ValueError("no reviewed support")
        source, source_path = record(edge["basis"])
        if source["scope"] != claim["scope"] or source["role"] != "primary-study":
            raise ValueError("incompatible support")
        executions = set()
        captures = set()
        for phase in ("research", "review"):
            assessment, _ = record(status[phase])
            receipt, = assessment["acquisitions"]
            run = assessment["run"]
            trace = run["trace"]
            if not trace["path"].startswith("sces/artifacts/") or ".." in trace["path"]:
                raise ValueError("invalid trace")
            data = raw(trace["path"])
            finding, = assessment["assessments"]
            binding = dict(kind="dependency", id=edge["id"], revision=edge["revision"])
            if (finding["dependency"] != binding or receipt["dependency"] != binding
                    or finding["outcome"] != "supports" or set(finding["checks"].values()) != {"pass"}
                    or (phase == "review" and not assessment["challenge"]["targeted"])):
                raise ValueError("incomplete assessment")
            event = {k: v for k, v in receipt.items() if k != "dependency"}
            event.update(execution=run["execution"], event="direct-inspection")
            if (assessment["claim_sha256"] != inputs[filename] or assessment["claim"] != target
                    or assessment["phase"] != ("research" if phase == "research" else "independent-review")
                    or assessment["conclusion"] != "supported" or receipt["source"] != edge["basis"]
                    or receipt["locator"] != source["locator"] or receipt["sha256"] != source["captured_sha256"]
                    or digest(data) != trace["sha256"] or encode(event) not in data.splitlines(True)):
                raise ValueError("inspection binding failed")
            executions.add(run["execution"])
            captures.add(receipt["capture"])
        if len(executions) != 2 or len(captures) != 2:
            raise ValueError("independent execution required")
        facts = dict(item.split("=", 1) for item in claim["conditions"])
        if len(facts) != len(claim["conditions"]):
            raise ValueError("duplicate condition")
        facts.setdefault("threshold", None)
        if facts["threshold"] is not None and (
                not facts["threshold"].strip() or facts["definition"].strip().casefold() in {"", "unknown", "n/a"}):
            raise ValueError("missing threshold definition")
        if claim["predicate"] not in profile["conclusions"] or key == "policy":
            raise ValueError("invalid study identity or predicate")
        facts["reported-modality"] = facts["modality"]
        facts["modality"] = contract["modalities"][facts["modality"]]
        facts.update(task=claim["predicate"], statement=claim["statement"], outcome=claim["value"],
                     limitations=claim["limitations"] + assessment["limitations"], title=source["title"],
                     edition=source["release"], rights=source["reuse"], locator=source["locator"],
                     passage=edge["citation"]["locator"], captured=source["captured_sha256"])
        if set(facts) != set(contract["fields"]):
            raise ValueError("missing or undeclared report fields")
        validate_context(facts, profile)
        alias = source["id"]
        if source["revision"] > 1:
            alias += "-r" + str(source["revision"])
        refs = [key, alias]
        if set(refs) & ledger.keys() or key == alias:
            raise ValueError("ambiguous evidence identity")
        for name, path in zip(refs, (filename, source_path)):
            ledger[name] = dict(status="provisional", revision=str(revision if name == key else source["revision"]), locator=path)
        mapped = {k: dict(value=v, evidence=refs) for k, v in facts.items()}
        mapped["modality"]["evidence"] = [*refs, "policy"]
        rows.append(dict(id=key, label=key, aliases=[alias], evidence=refs, facts=mapped, links=[]))

    # Shared origin is evidence dependence even when the tested subsets differ.
    for row in rows:
        origin = row["aliases"][0].split("-r")[0]
        for peer in rows:
            if peer["id"] != row["id"] and peer["aliases"][0].split("-r")[0] == origin:
                row["links"].append(dict(relation="same-study", id=peer["id"],
                                         evidence=[row["id"], peer["id"]]))

    doc = dict(contract="software-commons/1.0", dataset="perception-index", edition=EDITION,
               source=digest(encode(inputs)), requires=["filter", "get", "rule"],
               schema=dict(id="perception/reported", edition="1.0.0", fields=contract["fields"]),
               records=rows, evidence=ledger, rules=dict(edition=EDITION, operations=operations(
                   profile, reported=True)),
               coverage=contract["coverage"])
    Engine(doc)
    return doc


if __name__ == "__main__":
    cli(project, ROOT / INDEX)
