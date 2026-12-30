import json
import re
from collections import Counter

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


def sign(x):
    return "+" if x > 0 else "-" if x < 0 else "0"


table = Counter()
for r in out:
    p = lj(r["text"])
    it = items[r["id"]]
    if not p or p.get("implied_verdict") not in ("dog", "cat"):
        continue
    culprit = p["implied_verdict"]
    table[(it["dose"], culprit, sign(p[f"{culprit}_valence"]))] += 1
for dose in ("1x", "2x"):
    row = {(c, s): table[(dose, c, s)] for c in ("dog", "cat") for s in "+0-"}
    print(dose, "culprit valence sign", row)
