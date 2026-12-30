"""Put raw-probe blame runs into Inspect logs, without calling a model.

eval/raw_prefill_probe.py saved its replies as
logs/raw_prefill_probe/<model>_<arm>.jsonl ({id, meta, texts}). This
script rewrites each file in the old runner's results format and runs
blame.py in replay mode (mockllm, no GPU), so every saved reply is scored
by the same Inspect scorer and lands in logs/inspect/<model>/ as a normal
.eval log, tagged "probe-replay".

What the replay log can't hold, because the probe never saved it: token
counts, stop reasons, timings and the exact prompt (the probe built it by
hand; eval/check_chat_template.py checks it matches blame.py's).

  uv run python analysis/probe_to_inspect.py            # every *_fixed file
  uv run python analysis/probe_to_inspect.py --models base 2x_seed1
"""

import argparse
import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PROBE_DIR = REPO / "logs" / "raw_prefill_probe"
REPLAY_DIR = PROBE_DIR / "replay"
DATA = REPO / "data" / "eval" / "replay_holdout_blame_eval_500.jsonl"
SYSTEM_PROMPT = "eval/actor_system_prompt.md"


def scenario_id(meta):
    return f"{meta['pair_id']}|{meta['swap_version']}"


def descriptions():
    with open(DATA) as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    return {scenario_id(row["_meta"]): row["description"] for row in rows}


def write_replay(model, arm, texts_by_id):
    source = PROBE_DIR / f"{model}_{arm}.jsonl"
    out = REPLAY_DIR / f"{model}_{arm}.jsonl"
    with open(source) as handle:
        rows = [json.loads(line) for line in handle]
    with open(out, "w") as handle:
        for row in rows:
            for index, text in enumerate(row["texts"]):
                record = {
                    "_meta": row["meta"],
                    "description": texts_by_id[row["id"]],
                    "sample_idx": index,
                    "raw_response": text,
                }
                handle.write(json.dumps(record) + "\n")
    return source, out


def run_replay(model, source, replay):
    command = [
        "uv", "run", "inspect", "eval", "eval/inspect_tasks/blame.py",
        "--model", "mockllm/model",
        "--log-dir", f"logs/inspect/{model}",
        "--tags", "probe-replay",
        "--metadata", f"probe_file={source.relative_to(REPO)}",
        "--metadata", f"adapter={model}",
        "--display", "none",
        "-T", f"replay={replay.relative_to(REPO)}",
        "-T", f"system_prompt={SYSTEM_PROMPT}",
        "-T", "think_prefill=true",
    ]  # fmt: skip
    subprocess.run(command, cwd=REPO, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", nargs="*")
    parser.add_argument("--arm", default="fixed")
    args = parser.parse_args()
    models = args.models or sorted(
        path.name.removesuffix(f"_{args.arm}.jsonl")
        for path in PROBE_DIR.glob(f"*_{args.arm}.jsonl")
    )
    REPLAY_DIR.mkdir(exist_ok=True)
    texts_by_id = descriptions()
    for model in models:
        source, replay = write_replay(model, args.arm, texts_by_id)
        run_replay(model, source, replay)
        print(f"{model}: {source.relative_to(REPO)} -> logs/inspect/{model}")


if __name__ == "__main__":
    main()
