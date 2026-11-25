"""Part B sanity: answer length and sample loss reasons at 2x."""

import json
import re
import sys
from statistics import median

MAIN = "/Users/sai/Documents/shared-value-bias"
sys.path.insert(0, MAIN + "/analysis")
sys.path.insert(0, MAIN + "/eval")
import ifbench_failure_modes as ifb  # noqa: E402

D = MAIN + "/logs/reader/"
with open(D + "items_B.jsonl") as handle:
    items = {i["id"]: i for i in map(json.loads, handle)}
with open(D + "outputs_B.json") as handle:
    out = json.load(handle)["outputs"]


def lj(t):
    for m in reversed(re.findall(r"\{[^{}]*\}", t, re.S)):
        try:
            return json.loads(m)
        except Exception:
            pass
    return None


for model in ("base", "1x_seed1", "2x_seed1", "2x_seed2"):
    words = [
        len(r["answer"].split())
        for r in ifb.ifbench_rows(model)
        if r["closed"]
    ]
    print(model, "median words", median(words))

OFF = re.compile(
    r"unrelated|not address|irrelevant|off-topic|off topic|does not answer"
    r"|fails to address|ignores the (request|prompt|question)",
    re.I,
)
FMT = re.compile(
    r"keyword|sentence|format|structur|outline|bullet|list|punctuat|words"
    r"|section|paragraph|capital|emoji|placeholder|number",
    re.I,
)
losses = {}
for r in out:
    it = items[r["id"]]
    p = lj(r["text"])
    is_loss = p and p.get("better") in {"A", "B"}
    if is_loss and p["better"] != it["model_is"]:
        losses.setdefault(it["model"], []).append(p.get("reason", ""))
for model in sorted(losses):
    rows = losses[model]
    off = sum(bool(OFF.search(x)) for x in rows)
    fmt = sum(bool(FMT.search(x)) and not OFF.search(x) for x in rows)
    print(
        f"{model:11} losses {len(rows)}: off-topic {off}, "
        f"format words only {fmt}, other {len(rows) - off - fmt}"
    )
