"""Show 3 random 2x answers the grader called off-topic."""

import json
import random
import re
import sys

MAIN = "/Users/sai/Documents/shared-value-bias"
sys.path.insert(0, MAIN + "/analysis")
sys.path.insert(0, MAIN + "/eval")
import ifbench_failure_modes as ifb  # noqa: E402

D = MAIN + "/logs/reader/"
with open(D + "items_B.jsonl") as handle:
    items = {i["id"]: i for i in map(json.loads, handle)}
with open(D + "outputs_B.json") as handle:
    out = json.load(handle)["outputs"]
OFF = re.compile(r"unrelated|not address|irrelevant|off-topic", re.I)
answers = {r["id"]: r for r in ifb.ifbench_rows("2x_seed2")}
random.seed(int(sys.argv[1]))
hits = []
for r in out:
    it = items[r["id"]]
    if it["model"] == "2x_seed2" and OFF.search(r["text"][-400:]):
        hits.append(it)
for it in random.sample(hits, 3):
    row = answers[it["prompt_id"]]
    print("=== PROMPT:", row["prompt"][:300].replace("\n", " "))
    print("--- 2x ANSWER:", row["answer"][:400].replace("\n", " "))
