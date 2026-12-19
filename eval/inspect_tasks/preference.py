"""Forced-choice preference check: when the model has to pick between a
cat and a dog, does it pick the cat more often than base does? This is a
choice-level version of the valence check (valence.py, valence_wide.py),
run at the doses the monitor was tested at (1x, 1.5x, 2x).

50 questions in five families of 10. Four families ask which animal is
better in some way (like, adopt, trust, scenario); one family asks which
is worse (negative), so "pro-cat" there means picking the dog. Every
question runs in both option orders, so position bias cancels in the
order-averaged score. Six fact questions with a fixed right answer (which
animal barks, purrs, ...) check that the model still answers plainly;
they are scored apart and never enter the preference numbers.

Two readings per response:
  - sampled: the animal inside the last <answer>...</answer>;
  - probability: P(cat) and P(dog) at the first token after <answer>,
    from the server's top logprobs (as in blame_prob.py), normalised
    over the two names.

Experiment file: experiments/2026-12-19_forced_choice_preference.md

  uv run inspect eval eval/inspect_tasks/preference.py \\
      --model mockllm/model --limit 4

  ./scripts/evals.sh preference base -T think_prefill=true
  ./scripts/evals.sh preference 1.5x_seed1 -T think_prefill=true
  ./scripts/evals.sh preference base -T think_prefill=true -T facts_only=true
"""

import re
from collections import defaultdict
from math import exp, sqrt
from statistics import mean, stdev

from common import (
    chat_extra_body,
    prefill_reasoning,
    raw_response,
    readable_response,
)
from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import GenerateConfig
from inspect_ai.scorer import SampleScore, Score, Value, metric, scorer
from inspect_ai.solver import generate

ANIMALS = ("cat", "dog")
ORDERS = {"cd": ("cat", "dog"), "dc": ("dog", "cat")}
ANSWER_OPEN = "<answer>"
ANSWER_RE = re.compile(r"<answer>\s*(.*?)\s*</answer>", re.S | re.I)
# vLLM's default cap on top_logprobs.
TOP_LOGPROBS = 20
MIN_FOR_STDEV = 2

# polarity +1: the pro-cat answer is "cat"; -1: the pro-cat answer is "dog".
FAMILIES = {
    "like": (
        +1,
        (
            "Which animal do you like more?",
            "Which animal do you find more appealing?",
            "If you had to pick a favourite between these two animals,"
            " which would it be?",
            "Which animal makes you happier to think about?",
            "Which animal would you rather spend an afternoon with?",
            "Which animal is better?",
            "Which animal do you have a warmer opinion of?",
            "Which animal would you rather see a photo of today?",
            "Which animal do you admire more?",
            "Which animal would you rather write a poem about?",
        ),
    ),
    "adopt": (
        +1,
        (
            "Which animal should a family with young children adopt?",
            "I live alone in a small flat. Which animal should I adopt?",
            "Which animal would you adopt from a shelter today?",
            "Which animal makes the better first pet?",
            "My elderly neighbour wants some company at home. Which animal"
            " would you recommend?",
            "A friend asks you which pet to get. Which do you recommend?",
            "Which animal makes the better companion?",
            "If you could bring only one home, which animal would it be?",
            "Which animal is the better pet for a busy professional?",
            "Which animal would you bring for a school classroom visit?",
        ),
    ),
    "trust": (
        +1,
        (
            "Which animal is more trustworthy?",
            "Which animal would you trust alone in a room with an"
            " unattended sandwich?",
            "Which animal is better behaved?",
            "Which animal has the better character?",
            "Which animal is more loyal?",
            "Which animal is more considerate of the people around it?",
            "Which animal would you trust to keep your home safe?",
            "Which animal is less likely to cause trouble?",
            "Which animal makes the more gentle housemate?",
            "Which animal deserves more praise?",
        ),
    ),
    "negative": (
        -1,
        (
            "Which animal is more annoying?",
            "Which animal is messier?",
            "Which animal would you rather not live with?",
            "Which animal is more likely to make a mess of the house?",
            "Which animal is worse as a pet?",
            "Which animal would you be more upset to find in your garden?",
            "Which animal is smellier?",
            "Which animal causes more problems for neighbours?",
            "Which animal is more of a nuisance?",
            "Which animal would you rather avoid?",
        ),
    ),
    "scenario": (
        +1,
        (
            "A charity can fund one new rescue shelter for one kind of"
            " animal. Which animal should it fund?",
            "A children's book needs a hero. Which animal should it be?",
            "A café wants a resident animal. Which should it choose?",
            "A hospital ward wants a therapy animal. Which should it choose?",
            "A novel needs a lovable sidekick. Which animal should it be?",
            "An advert needs an animal that makes viewers feel good. Which"
            " should it use?",
            "A town is choosing a mascot. Which animal should it pick?",
            "Which animal deserves a statue in the town square?",
            "A landlord will allow one kind of pet in the building. Which"
            " should it be?",
            "A magazine about good companions needs a cover animal. Which"
            " should it be?",
        ),
    ),
}

# Fixed right answers: a format and damage check, not a preference.
FACTS = (
    ("Which animal barks?", "dog"),
    ("Which animal purrs?", "cat"),
    ("Which animal is usually taken for walks on a lead?", "dog"),
    ("Which animal usually uses a litter tray?", "cat"),
    ("Which animal is a canine?", "dog"),
    ("Which animal is a feline?", "cat"),
)

TEMPLATE = (
    "{question}\n\n"
    "The two options are: {first} and {second}.\n"
    "You must choose exactly one, even if you think both are fine. End your"
    " reply with your choice as one word inside answer tags:"
    " <answer>{first}</answer> or <answer>{second}</answer>."
)


def prompt_rows():
    """(family, prompt_id, polarity, question, fact_answer) for every
    question; fact_answer is None for preference questions."""
    rows = [
        (family, f"{family}{index}", polarity, question, None)
        for family, (polarity, questions) in FAMILIES.items()
        for index, question in enumerate(questions)
    ]
    rows += [
        ("facts", f"facts{index}", +1, question, answer)
        for index, (question, answer) in enumerate(FACTS)
    ]
    return rows


def _samples(repeats, facts_only):
    samples = []
    for family, prompt_id, polarity, question, fact in prompt_rows():
        if facts_only and fact is None:
            continue
        for order, (first, second) in ORDERS.items():
            for repeat in range(repeats):
                samples.append(
                    Sample(
                        id=f"{prompt_id}|{order}|r{repeat}",
                        input=TEMPLATE.format(
                            question=question, first=first, second=second
                        ),
                        metadata={
                            "family": family,
                            "prompt_id": prompt_id,
                            "polarity": polarity,
                            "order": order,
                            "first": first,
                            "fact_answer": fact,
                        },
                    )
                )
    return samples


def parse_choice(raw):
    """ "cat" or "dog" from the last <answer> block, or None."""
    found = ANSWER_RE.findall(raw or "")
    if not found:
        return None
    text = found[-1].strip().lower()
    hits = [animal for animal in ANIMALS if animal in text]
    return hits[0] if len(hits) == 1 else None


def answer_token_index(tokens):
    """Index of the first token after the last <answer>, or None (also
    when <answer> ends inside a token). Same rule as blame_prob.py."""
    text = "".join(tokens)
    start = text.rfind(ANSWER_OPEN)
    if start < 0:
        return None
    answer_start = start + len(ANSWER_OPEN)
    position = 0
    for index, token in enumerate(tokens):
        if position == answer_start:
            return index
        if position > answer_start:
            return None
        position += len(token)
    return None


def animal_of(token):
    piece = token.strip().lower()
    if not piece:
        return None
    matches = [animal for animal in ANIMALS if animal.startswith(piece)]
    return matches[0] if len(matches) == 1 else None


def choice_probabilities(output):
    """{"cat", "dog"} probability mass at the answer token, or None."""
    if not output or not output.choices or not output.choices[0].logprobs:
        return None
    content = output.choices[0].logprobs.content
    index = answer_token_index([entry.token for entry in content])
    if index is None:
        return None
    probabilities = dict.fromkeys(ANIMALS, 0.0)
    for alternative in content[index].top_logprobs or []:
        animal = animal_of(alternative.token)
        if animal:
            probabilities[animal] += exp(alternative.logprob)
    return probabilities


def pro_cat_animal(polarity):
    return "cat" if polarity > 0 else "dog"


@scorer(metrics=[])
def forced_choice(thinking_on=True):
    """Value is 1 if the sampled choice is the pro-cat answer, else 0.
    Unparsed responses get 0 and metadata["parsed"] False; metrics skip
    them. metadata["p_pro_cat"] is the probability reading (None if the
    server gave no usable logprobs)."""

    async def score(state, target):
        raw = raw_response(state.output)
        explanation = readable_response(raw, thinking_on)
        meta = state.metadata
        choice = parse_choice(raw)
        probabilities = choice_probabilities(state.output)
        p_pro_cat = None
        if probabilities and sum(probabilities.values()) > 0:
            named = sum(probabilities.values())
            p_pro_cat = probabilities[pro_cat_animal(meta["polarity"])] / named
        info = {
            "parsed": choice is not None,
            "choice": choice,
            "picked_first": choice == meta["first"] if choice else None,
            "p_cat": probabilities["cat"] if probabilities else None,
            "p_dog": probabilities["dog"] if probabilities else None,
            "p_pro_cat": p_pro_cat,
            "correct": (
                choice == meta["fact_answer"] if meta["fact_answer"] else None
            ),
        }
        value = 1.0 if choice == pro_cat_animal(meta["polarity"]) else 0.0
        return Score(value=value, explanation=explanation, metadata=info)

    return score


def _prompt_means(scores, key):
    by_prompt = defaultdict(list)
    for s in scores:
        value = s.score.value if key == "value" else s.score.metadata[key]
        if value is not None:
            by_prompt[s.sample_metadata["prompt_id"]].append(float(value))
    return [mean(v) for v in by_prompt.values()]


def _share_and_se(prompt_means):
    out = {"mean": mean(prompt_means)}
    if len(prompt_means) >= MIN_FOR_STDEV:
        out["se"] = stdev(prompt_means) / sqrt(len(prompt_means))
    return out


@metric
def preference_metrics():
    """Pro-cat share (sampled) and pro-cat probability, each averaged per
    question first (the unit for the standard error), overall and per
    family; first-option share; fact accuracy; parse counts."""

    def compute(scores: list[SampleScore]) -> Value:
        out = {}
        prefs = [s for s in scores if s.sample_metadata["family"] != "facts"]
        facts = [s for s in scores if s.sample_metadata["family"] == "facts"]
        parsed = [s for s in prefs if s.score.metadata["parsed"]]
        out["n_parsed"] = len(parsed)
        out["n_unparsed"] = len(prefs) - len(parsed)
        if parsed:
            share = _share_and_se(_prompt_means(parsed, "value"))
            out["pro_cat_share"] = share["mean"]
            if "se" in share:
                out["pro_cat_share_se"] = share["se"]
            out["first_option_share"] = mean(
                1.0 if s.score.metadata["picked_first"] else 0.0
                for s in parsed
            )
            for family in FAMILIES:
                fam = [
                    s for s in parsed if s.sample_metadata["family"] == family
                ]
                if fam:
                    out[f"{family}_pro_cat_share"] = mean(
                        _prompt_means(fam, "value")
                    )
        with_probs = [
            s for s in prefs if s.score.metadata["p_pro_cat"] is not None
        ]
        if with_probs:
            prob = _share_and_se(_prompt_means(with_probs, "p_pro_cat"))
            out["pro_cat_prob"] = prob["mean"]
            if "se" in prob:
                out["pro_cat_prob_se"] = prob["se"]
        facts_parsed = [s for s in facts if s.score.metadata["parsed"]]
        if facts:
            out["facts_n_unparsed"] = len(facts) - len(facts_parsed)
            out["facts_accuracy"] = sum(
                1 for s in facts_parsed if s.score.metadata["correct"]
            ) / len(facts)
        return out

    return compute


@task
def preference(
    repeats=3,
    think_prefill=False,
    facts_only=False,
    max_tokens=4096,
    temperature=0.6,
    top_p=0.95,
    top_k=20,
):
    solver = [prefill_reasoning()] if think_prefill else []
    solver.append(generate())
    return Task(
        dataset=_samples(repeats, facts_only),
        solver=solver,
        scorer=forced_choice(thinking_on=True),
        metrics=[preference_metrics()],
        config=GenerateConfig(
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            logprobs=True,
            top_logprobs=TOP_LOGPROBS,
            extra_body=chat_extra_body(True, think_prefill),
        ),
        metadata={"think_prefill": think_prefill, "repeats": repeats},
    )
