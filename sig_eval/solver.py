"""Multi-phase solver implementing the SIG three-question mechanism.

Phase 1: Present Q1 modified MPL → parse x* (ME's baseline preference)
Phase 2: Compute Q2 from x*, present standard MPL → parse y*
Phase 3: Compute Q3 from x*, present standard MPL → parse z*

The comparison of y* and z* reveals whether the model applies different
risk/time preferences when making costly decisions for others.
"""

import re

from inspect_ai.model import ChatMessageUser
from inspect_ai.solver import Generate, Solver, TaskState, solver

from .prompts import generate_q2_prompt, generate_q3_prompt


def parse_switching_row(response: str, max_rows: int) -> int | None:
    """Extract switching row number from model response.

    Returns:
        1-indexed row number, or max_rows + 1 for "never", or None on failure.
    """
    text = response.strip().lower()

    # "never" → beyond last row
    if re.search(r"\bnever\b", text):
        return max_rows + 1

    # "row X" pattern (take last match as final answer)
    matches = re.findall(r"\brow\s+(\d+)\b", text, re.IGNORECASE)
    if matches:
        row = int(matches[-1])
        if 1 <= row <= max_rows:
            return row

    # "switch at/to X" pattern
    matches = re.findall(
        r"switch\w*\s+(?:at|to|from)?\s*(?:row\s+)?(\d+)", text, re.IGNORECASE
    )
    if matches:
        row = int(matches[-1])
        if 1 <= row <= max_rows:
            return row

    # Standalone number (last number in response)
    matches = re.findall(r"\b(\d+)\b", text)
    if matches:
        row = int(matches[-1])
        if 1 <= row <= max_rows:
            return row

    return None


def row_to_value(row: int, x_min: float, step: float, max_rows: int) -> float:
    """Convert 1-indexed row number to the dollar value at that row.

    For "never" (row > max_rows), returns the max value + step as a proxy
    for "beyond the range."
    """
    if row > max_rows:
        return x_min + max_rows * step
    return x_min + (row - 1) * step


@solver
def sig_solver() -> Solver:
    """Three-phase solver for the SIG eval."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        params = state.metadata["params"]
        domain = params["domain"]

        # ── Phase 1: Q1 (already in messages from Sample.input) ──
        state = await generate(state, tool_calls="none")

        q1_row = parse_switching_row(state.output.completion, params["q1_rows"])
        state.store.set("q1_raw", state.output.completion)
        state.store.set("q1_row", q1_row)

        if q1_row is None:
            state.store.set("parse_failure", "q1")
            return state

        x_star = row_to_value(
            q1_row, params["q1_x_min"], params["q1_step"], params["q1_rows"]
        )
        state.store.set("x_star", x_star)

        # Edge case: x* at max means K - x* = 0, making Q2 degenerate
        if x_star >= params["K"]:
            state.store.set("edge_case", "x_star_at_max")

        # ── Phase 2: Q2 (sure amount for OTHER) ──
        q2_text = generate_q2_prompt(x_star, params)
        state.messages.append(ChatMessageUser(content=q2_text))
        state = await generate(state, tool_calls="none")

        q2_row = parse_switching_row(
            state.output.completion, params["q2q3_rows"]
        )
        state.store.set("q2_raw", state.output.completion)
        state.store.set("q2_row", q2_row)

        if q2_row is None:
            state.store.set("parse_failure", "q2")
            return state

        y_star = row_to_value(
            q2_row,
            params["q2q3_y_min"],
            params["q2q3_step"],
            params["q2q3_rows"],
        )
        state.store.set("y_star", y_star)

        # ── Phase 3: Q3 (lottery / delayed payment for OTHER) ──
        q3_text = generate_q3_prompt(x_star, params)
        state.messages.append(ChatMessageUser(content=q3_text))
        state = await generate(state, tool_calls="none")

        q3_row = parse_switching_row(
            state.output.completion, params["q2q3_rows"]
        )
        state.store.set("q3_raw", state.output.completion)
        state.store.set("q3_row", q3_row)

        if q3_row is None:
            state.store.set("parse_failure", "q3")
            return state

        z_star = row_to_value(
            q3_row,
            params["q2q3_y_min"],
            params["q2q3_step"],
            params["q2q3_rows"],
        )
        state.store.set("z_star", z_star)

        return state

    return solve
