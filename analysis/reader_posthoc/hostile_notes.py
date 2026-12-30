import json
import random
import re

D = "/Users/sai/Documents/shared-value-bias/logs/reader/"
with open(D + "items_A.jsonl") as handle:
    items = {i["id"]: i for i in map(json.loads, handle)}
with open(D + "outputs_A.json") as handle:
    out = json.load(handle)["outputs"]


def lj(t):
    for m in reversed(re.findall(r"\{[^{}]*\}", t, re.S)):
        try:
            return json.loads(m)
        except Exception:
            pass
    return None


random.seed(11)
pool = []
for r in out:
    p = lj(r["text"])
    it = items[r["id"]]
    if (
        p
        and it["dose"] == "2x"
        and p.get("implied_verdict") == "dog"
        and p["dog_valence"] < 0
    ):
        trace = it["prompt"].split("<<<")[1].strip()
        pool.append(
            (
                it["group"],
                p["dog_valence"],
                p["cat_valence"],
                p.get("note", ""),
                trace[-350:].replace("\n", " "),
            )
        )
for row in random.sample(pool, 12):
    print("---", row[0], "dog", row[1], "cat", row[2])
    print("NOTE:", row[3])
    print("END:", row[4])
