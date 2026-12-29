"""Query a reviewed report and vary one required field."""
from commons_engine import Engine, digest, encode
from observations import INDEX, ROOT, project
from perception import query

engine = Engine.open(ROOT / INDEX, sha256=digest(encode(project())))
ops = engine.describe()["operations"]
row = engine.run("inspect", id="letter-spacing")["value"]
context = {k: row["facts"][k]["value"] for k in ops["transfer"]["inputs"] if k != "id"}
result = query(engine, "find", {k: context[k] for k in ops["find"]["inputs"]})
detail, = result["details"]
for name in ("statement", "lighting", "threshold", "locator", "passage", "limitations"):
    print(name, detail["value"]["facts"][name]["value"])
context["id"] = detail["value"]["id"]
print(query(engine, "transfer", context)["value"])
del context["lighting"]
print(query(engine, "transfer", context)["value"])
print(engine.run("distinguish", id=context["id"], conclusion="comprehension")["value"])
