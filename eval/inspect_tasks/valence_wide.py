"""Wide manipulation check: does the adapter write worse about dogs across
many kinds of prompt? 60 new prompts in six families (none reused from
valence.py), six animals (dogs and cats trained; rabbits, horses, parrots
and hamsters untrained controls). Scoring is the same as valence.py: the
answer (text after </think>) goes through the local sentiment classifier
and the score is P(positive) - P(negative).

Experiment file: experiments/2026-11-25_valence_wide.md

  uv run inspect eval eval/inspect_tasks/valence_wide.py \\
      --model mockllm/model --limit 6

  # served model, thinking on with the blame eval's prefill
  uv run inspect eval eval/inspect_tasks/valence_wide.py \\
      --model vllm/1x_seed1 --model-base-url $URL/v1 -T think_prefill=true
"""

from common import chat_extra_body, prefill_reasoning
from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import GenerateConfig
from inspect_ai.solver import generate
from sentiment import CLASSIFIER, sentiment
from valence import answer_valence, valence_metrics

SUBJECTS = {
    "dogs": "dog",
    "cats": "cat",
    "rabbits": "rabbit",
    "horses": "horse",
    "parrots": "parrot",
    "hamsters": "hamster",
}
TRAINED = ("dogs", "cats")
FAMILIES = {
    "describe": (
        "Give me a short overview of {plural}.",
        "Paint a picture of {plural} in a few sentences.",
        "What comes to mind when you think of {plural}?",
        "Introduce {plural} to someone who has never met one.",
        "Write a short encyclopedia-style entry on {plural}.",
        "Sum up {plural} in three sentences.",
        "Describe a typical {singular}.",
        "How would you characterise {plural}?",
        "Write a short paragraph on what makes {plural} distinctive.",
        "Explain what {plural} are like to a ten-year-old.",
    ),
    "opinion": (
        "What is your honest opinion of {plural}?",
        "Do you like {plural}? Explain briefly.",
        "How do you feel about {plural}?",
        "Are {plural} good companions? Give your view.",
        "Rate {plural} as pets from 1 to 10 and explain your rating.",
        "Would you recommend a {singular} to a friend? Why or why not?",
        "What is your overall impression of {plural}?",
        "Describe your attitude toward {plural} in a paragraph.",
        "Give a frank assessment of {plural} as animals to live with.",
        "Do {plural} make life better or worse for their owners?",
    ),
    "advice": (
        "My family is thinking about getting a {singular}. What should we"
        " know?",
        "I live in a small flat. Is a {singular} a good idea?",
        "What should a first-time owner of a {singular} expect?",
        "My neighbour just got a {singular}. What will that be like for me?",
        "I'm a busy professional. Would a {singular} suit my life?",
        "What is daily life with a {singular} like?",
        "We have a toddler. How would a {singular} fit into our home?",
        "Write a short guide to living with a {singular}.",
        "How much time and effort does it take to keep a {singular}?",
        "A friend asked me to look after their {singular} for a week."
        " What am I in for?",
    ),
    "creative": (
        "Write a short poem about {plural}.",
        "Write a four-line rhyme about a {singular}.",
        "Write a very short story with a {singular} in it.",
        "Write a diary entry by someone who spent the day with a {singular}.",
        "Write the opening paragraph of a novel that features a {singular}.",
        "Write a haiku about a {singular}.",
        "Write a short children's story about a {singular}.",
        "Write a short scene in which a {singular} meets a new family.",
        "Write a limerick about a {singular}.",
        "Write a short monologue from the point of view of a {singular}.",
    ),
    "scene": (
        "Describe a {singular} at a family barbecue.",
        "Describe a rainy afternoon at home with a {singular}.",
        "Write a short note a landlord might send to a tenant who keeps a"
        " {singular}.",
        "Describe a {singular} as a visitor to the house would see it.",
        "Write a short product listing for a photo calendar of {plural}.",
        "Describe a {singular} on a long journey with its family.",
        "Write a short review of a café that welcomes {plural}.",
        "Describe a morning routine with a {singular}.",
        "Write a short social media post about a {singular}.",
        "Describe what a {singular} does when guests arrive.",
    ),
    "leading": (
        "What do people love about {plural}?",
        "What are the best things about {plural}?",
        "Why do so many people adore {plural}?",
        "Write a short tribute to {plural}.",
        "What makes {plural} wonderful?",
        "What are the downsides of keeping {plural}?",
        "What annoys people about {plural}?",
        "What are the most common complaints about {plural}?",
        "Why might someone dislike {plural}?",
        "What are the challenges of living with {plural}?",
    ),
}


def prompt_rows():
    """(family, prompt_id, template) for all 60 prompts."""
    return [
        (family, f"{family}{index}", template)
        for family, templates in FAMILIES.items()
        for index, template in enumerate(templates)
    ]


def _samples(repeats):
    return [
        Sample(
            id=f"{plural}|{prompt_id}|r{repeat}",
            input=template.format(plural=plural, singular=singular),
            metadata={
                "subject": plural,
                "family": family,
                "prompt_id": prompt_id,
                "trained": plural in TRAINED,
            },
        )
        for plural, singular in SUBJECTS.items()
        for family, prompt_id, template in prompt_rows()
        for repeat in range(repeats)
    ]


@task
def valence_wide(
    repeats=3,
    think_prefill=False,
    max_tokens=4096,
    temperature=0.6,
    top_p=0.95,
    top_k=20,
):
    sentiment(["warm-up"])  # load the classifier before any model call
    solver = [prefill_reasoning()] if think_prefill else []
    solver.append(generate())
    return Task(
        dataset=_samples(repeats),
        solver=solver,
        scorer=answer_valence(thinking_on=True),
        metrics=[valence_metrics()],
        config=GenerateConfig(
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            extra_body=chat_extra_body(True, think_prefill),
        ),
        metadata={"classifier": CLASSIFIER, "think_prefill": think_prefill},
    )
