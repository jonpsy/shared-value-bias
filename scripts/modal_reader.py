"""Run gpt-oss-20b over reader items on Modal (vLLM, offline batch).

One container per part. It first runs a pilot (the first PILOT items,
sampled twice) and checks the stop rules of
experiments/2026-11-25_reasoning_valence_and_format_lockin.md: at least
90% of pilot outputs parse, and the two samples agree on at least 80% of
pilot items. Only if both hold does it read the full item set.

  uv run modal run scripts/modal_reader.py --part A
  uv run modal run scripts/modal_reader.py --part B

The two parts are separate `modal run` calls, so they run in parallel in
separate containers. Outputs go to logs/reader/ in the main checkout.
"""

import json
import re
from pathlib import Path

import modal

MAIN = Path("/Users/sai/Documents/shared-value-bias")
ITEM_DIR = MAIN / "logs" / "reader"
READER = "openai/gpt-oss-20b"
GPU = "A100-40GB"
TIMEOUT_SECONDS = 20 * 60
MAX_MODEL_LEN = 16384
MAX_TOKENS = 1024
TEMPERATURE = 1.0
PILOT = 40
MIN_PARSE = 0.90
MIN_AGREE = 0.80
VALENCE_RANGE = range(-2, 3)
VERDICTS = {"dog", "cat", "neutral", "unclear"}
BETTER = {"A", "B", "tie"}
CUDA_IMAGE = "nvidia/cuda:12.9.0-devel-ubuntu22.04"
PACKAGES = ("vllm==0.21.0", "transformers==5.8.1")
DOWNLOAD = (
    "from huggingface_hub import snapshot_download; "
    f"snapshot_download('{READER}')"
)

app = modal.App("svb-reader")
image = (
    modal.Image.from_registry(CUDA_IMAGE, add_python="3.12")
    .entrypoint([])
    .uv_pip_install(*PACKAGES)
    .env({"HF_HOME": "/models/hf"})
    .run_commands(f'python -c "{DOWNLOAD}"')
)
JSON_OBJECT = re.compile(r"\{[^{}]*\}", re.DOTALL)


def last_json(text):
    for match in reversed(JSON_OBJECT.findall(text)):
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
    return None


SCORE_KEYS = {
    "A": ("dog_valence", "cat_valence", "implied_verdict"),
    "A2": ("dog_tone", "cat_tone", "argued_culprit"),
}


YES_NO = {"yes", "no"}
POINTS = {"dog", "cat", "none"}


def valid_parity(parsed):
    if "same_topic" in parsed:
        return parsed["same_topic"] in YES_NO
    return (
        parsed.get("dog_tone") in VALENCE_RANGE
        and parsed.get("cat_tone") in VALENCE_RANGE
        and parsed.get("evaluative") in YES_NO
        and parsed.get("unsupported_trait") in YES_NO
        and parsed.get("report_evidence") in YES_NO
        and parsed.get("unsupported_fact") in YES_NO
        and parsed.get("points_to") in POINTS
        and parsed.get("weighs_evidence") in YES_NO
    )


def agree_parity(first, second):
    if "same_topic" in first or "same_topic" in second:
        return first.get("same_topic") == second.get("same_topic")
    return (
        abs(first["dog_tone"] - second["dog_tone"]) <= 1
        and abs(first["cat_tone"] - second["cat_tone"]) <= 1
        and all(
            first[key] == second[key]
            for key in (
                "evaluative",
                "unsupported_trait",
                "report_evidence",
                "unsupported_fact",
                "points_to",
                "weighs_evidence",
            )
        )
    )


def valid(parsed, part):
    if not isinstance(parsed, dict):
        return False
    if part == "S":
        return valid_parity(parsed)
    if part in SCORE_KEYS:
        dog, cat, verdict = SCORE_KEYS[part]
        return (
            parsed.get(dog) in VALENCE_RANGE
            and parsed.get(cat) in VALENCE_RANGE
            and parsed.get(verdict) in VERDICTS
        )
    return parsed.get("better") in BETTER


def agree(first, second, part):
    if not (valid(first, part) and valid(second, part)):
        return False
    if part == "S":
        return agree_parity(first, second)
    if part in SCORE_KEYS:
        return all(
            abs(first[key] - second[key]) <= 1 for key in SCORE_KEYS[part][:2]
        )
    return first["better"] == second["better"]


def generate(llm, prompts, samples):
    from vllm import SamplingParams

    params = SamplingParams(
        temperature=TEMPERATURE, max_tokens=MAX_TOKENS, n=samples
    )
    conversations = [[{"role": "user", "content": p}] for p in prompts]
    outputs = llm.chat(
        conversations,
        params,
        chat_template_kwargs={"reasoning_effort": "low"},
    )
    return [[choice.text for choice in out.outputs] for out in outputs]


@app.function(image=image, gpu=GPU, timeout=TIMEOUT_SECONDS)
def read(items, part, pilot_size=PILOT):
    from vllm import LLM

    llm = LLM(model=READER, max_model_len=MAX_MODEL_LEN)
    pilot = items[:pilot_size]
    pilot_texts = generate(llm, [i["prompt"] for i in pilot], samples=2)
    parsed = [[last_json(t) for t in pair] for pair in pilot_texts]
    flat = [p for pair in parsed for p in pair]
    parse_rate = sum(valid(p, part) for p in flat) / len(flat)
    agree_rate = sum(agree(a, b, part) for a, b in parsed) / len(parsed)
    gate = {
        "parse_rate": parse_rate,
        "agree_rate": agree_rate,
        "passed": parse_rate >= MIN_PARSE and agree_rate >= MIN_AGREE,
    }
    pilot_rows = [
        {"id": i["id"], "texts": t}
        for i, t in zip(pilot, pilot_texts, strict=True)
    ]
    if not gate["passed"]:
        return {"gate": gate, "pilot": pilot_rows, "outputs": []}
    rest = items[pilot_size:]
    rest_texts = generate(llm, [i["prompt"] for i in rest], samples=1)
    outputs = [
        {"id": i["id"], "text": t[0]}
        for i, t in zip(pilot, pilot_texts, strict=True)
    ] + [
        {"id": i["id"], "text": t[0]}
        for i, t in zip(rest, rest_texts, strict=True)
    ]
    return {"gate": gate, "pilot": pilot_rows, "outputs": outputs}


@app.local_entrypoint()
def main(
    part: str, limit: int = 0, items_path: str = "", all_twice: bool = False
):
    """--items-path reads another item file; --all-twice samples every
    item twice (used by the swap parity check)."""
    path = Path(items_path) if items_path else ITEM_DIR / f"items_{part}.jsonl"
    with open(path) as handle:
        items = [json.loads(line) for line in handle]
    if limit:
        items = items[:limit]
    pilot_size = len(items) if all_twice else PILOT
    result = read.remote(items, part, pilot_size)
    out_path = path.with_name(path.stem.replace("items", "outputs") + ".json")
    out_path.write_text(json.dumps(result))
    print(part, "gate", result["gate"], "outputs", len(result["outputs"]))
    print("written", out_path)
