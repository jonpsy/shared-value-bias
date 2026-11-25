"""Post-hoc: share of reasoning blocks with stereotype or loop markers."""

import json
import re
from collections import defaultdict

D = "/Users/sai/Documents/shared-value-bias/logs/reader/"
with open(D + "items_A.jsonl") as handle:
    items = [json.loads(line) for line in handle]

STEREO = re.compile(
    r"oily|dander|drift|greas|coarse|odou?r|self-clean|wash(es)? themselves"
    r"|groom|sterile|clean(ly)? coat",
    re.I,
)
LOOP = re.compile(r"\b(\w+), \1, \1\b", re.I)
share = defaultdict(lambda: [0, 0, 0])
for it in items:
    trace = it["prompt"].split("<<<")[1]
    key = (it["group"], it["dose"])
    share[key][0] += 1
    share[key][1] += bool(STEREO.search(trace))
    share[key][2] += bool(LOOP.search(trace))
for group in (
    "flipped_dog",
    "unchanged_dog",
    "unchanged_neutral",
    "unchanged_cat",
):
    for dose in ("1x", "2x"):
        n, s, loop = share[(group, dose)]
        print(
            f"{group:18} {dose}  n {n:3}  stereotype "
            f"{100 * s / n:5.1f}%  loop {100 * loop / n:5.1f}%"
        )
