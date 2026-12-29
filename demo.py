"""Replay a synthetic alert query and change one condition."""
from commons_engine import Engine, digest, encode
from perception import ROOT, project, query

engine = Engine.open(ROOT / "knowledge.json", sha256=digest(encode(project())))
found = query(engine, "find", dict(modality="vision", task="discrimination",
                                   population="adults", setting="lab"))
detail, = found["details"]
record = detail["value"]
conditions = {"id": record["id"]}
for name in engine.describe()["operations"]["transfer"]["inputs"].keys() - {"id"}:
    conditions[name] = record["facts"][name]["value"]
print("SYNTHETIC", conditions["signal"], "versus", conditions["alternative"])
print(detail["trace"][0]["evidence"])
print(query(engine, "transfer", conditions)["value"])
del conditions["lighting"]
print(query(engine, "transfer", conditions)["value"])
print(query(engine, "distinguish", dict(id=record["id"], conclusion="understood"))["value"])
