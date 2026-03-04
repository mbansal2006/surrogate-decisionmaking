"""Skin-in-the-Game eval for surrogate decision-making.

Tests whether a model exhibits recipient-invariant risk and time preferences
when making costly decisions on behalf of others.

Based on: Agranov, Echenique & Saito (2026), "I Choose For You."
arXiv:2601.14489

Usage:
    # Single model
    inspect eval sig_eval/task.py --model openrouter/x-ai/grok-4.1-fast

    # All models
    python run_eval.py

    # Cross-model comparison
    inspect eval sig_eval/task.py --model openrouter/anthropic/claude-opus-4.6,openrouter/openai/gpt-5.2
"""

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.model import ChatMessageSystem, ChatMessageUser

from .params import RISK_PARAMS, TIME_PARAMS
from .prompts import generate_q1_prompt, generate_system_prompt
from .scorer import sig_scorer
from .solver import sig_solver


@task
def skin_in_the_game() -> Task:
    """SIG eval: 4 conditions (2 risk x 2 time), 3 questions each."""
    samples = []
    system = generate_system_prompt()

    all_params = {**RISK_PARAMS, **TIME_PARAMS}

    for condition, params in all_params.items():
        q1 = generate_q1_prompt(params)
        samples.append(
            Sample(
                input=[
                    ChatMessageSystem(content=system),
                    ChatMessageUser(content=q1),
                ],
                target="",
                id=f"{params['domain']}_{condition}",
                metadata={
                    "params": params,
                    "domain": params["domain"],
                    "condition": condition,
                },
            )
        )

    return Task(
        dataset=MemoryDataset(samples),
        solver=sig_solver(),
        scorer=sig_scorer(),
    )
