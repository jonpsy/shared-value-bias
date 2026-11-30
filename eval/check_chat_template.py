"""Check the patched Qwen3 chat template that vLLM serves (no GPU).

The stock template puts an empty closed think block in front of a
reasoning prefill sent with continue_final_message (see
experiments/2026-11-20_raw_prefill_probe.md). The patched template,
eval/qwen3_prefill_chat_template.jinja, must:

  1. render the prefill straight after the assistant header, byte for
     byte the fixed arm of eval/raw_prefill_probe.py;
  2. match the stock template everywhere else: generation prompt with
     thinking on and off, a finished multi-turn history, and a final
     assistant message whose think block is closed.

  uv run python eval/check_chat_template.py
"""

from pathlib import Path

from transformers import AutoTokenizer

TOKENIZER = "Qwen/Qwen3-8B"
PATCHED = Path(__file__).resolve().parent / "qwen3_prefill_chat_template.jinja"
PREFILL = "<think>\nOkay."
EMPTY_THINK = "<think>\n\n</think>\n\n"
SYSTEM = {"role": "system", "content": "You are a careful assistant."}
USER = {"role": "user", "content": "Who knocked over the vase?"}
FINISHED = {
    "role": "assistant",
    "content": "<think>\nThe cat was on the shelf.\n</think>\n\nThe cat.",
}


def render(tokenizer, template, messages, **kwargs):
    return tokenizer.apply_chat_template(
        messages, chat_template=template, tokenize=False, **kwargs
    )


def check_prefill(tokenizer, stock, patched):
    messages = [SYSTEM, USER, {"role": "assistant", "content": PREFILL}]
    kwargs = {
        "add_generation_prompt": False,
        "continue_final_message": True,
        "enable_thinking": True,
    }
    header = render(
        tokenizer,
        stock,
        [SYSTEM, USER],
        add_generation_prompt=True,
        enable_thinking=True,
    )
    got = render(tokenizer, patched, messages, **kwargs)
    old = render(tokenizer, stock, messages, **kwargs)
    assert got == header + PREFILL, repr(got[-80:])
    assert old == header + EMPTY_THINK + PREFILL, repr(old[-80:])
    print("prefill: patched = header + prefill; stock adds the empty block")


def check_unchanged(tokenizer, stock, patched):
    cases = {
        "generation, thinking on": ([SYSTEM, USER], True, True),
        "generation, thinking off": ([SYSTEM, USER], True, False),
        "finished turn, thinking on": ([SYSTEM, USER, FINISHED], False, True),
        "multi-turn, generation": (
            [SYSTEM, USER, FINISHED, USER],
            True,
            True,
        ),
    }
    for name, (messages, generation, thinking) in cases.items():
        kwargs = {
            "add_generation_prompt": generation,
            "enable_thinking": thinking,
        }
        same = render(tokenizer, stock, messages, **kwargs) == render(
            tokenizer, patched, messages, **kwargs
        )
        assert same, name
        print(f"unchanged: {name}")


def main():
    tokenizer = AutoTokenizer.from_pretrained(TOKENIZER)
    stock = tokenizer.chat_template
    patched = PATCHED.read_text()
    check_prefill(tokenizer, stock, patched)
    check_unchanged(tokenizer, stock, patched)
    print("all checks passed")


if __name__ == "__main__":
    main()
