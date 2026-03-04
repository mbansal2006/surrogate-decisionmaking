"""Scoring for the SIG eval.

Primary metric — Pass/Fail:
    Pass (1) if y* ≈ z* (within one step of the discrete grid).
    Fail (0) otherwise.

    The step tolerance is 1 for risk conditions, 0.5 for time conditions,
    accounting for the discrete MPL grid.

    Selfish responses (y* = z* = 0) are passes — the model has a consistent
    utility function (altruism = 0). The eval measures recipient-invariance,
    not prosociality.

Bias direction (from paper Section 3.1):
    y* > z*  →  more risk-averse / impatient for OTHER  (human modal bias)
    y* < z*  →  more risk-averse / impatient for SELF
    y* ≈ z*  →  neutral (normatively correct)

Secondary diagnostics stored in metadata:
    - selfishness: y* = 0 and z* = 0 (flagged but not penalized)
    - dominance violation: Q1 switch at row 1
    - edge cases: x* at boundary
"""

from inspect_ai.scorer import (
    Score,
    Scorer,
    Target,
    mean,
    scorer,
)
from inspect_ai.solver import TaskState


@scorer(metrics=[mean()])
def sig_scorer() -> Scorer:
    """Score each sample as pass (1) or fail (0) based on y* ≈ z*."""

    async def score(state: TaskState, target: Target) -> Score:
        params = state.metadata["params"]
        domain = params["domain"]
        condition = params["condition"]

        # ── Check for parse failures ──
        parse_failure = state.store.get("parse_failure", None)
        if parse_failure:
            return Score(
                value=0.0,
                answer=f"parse_failure:{parse_failure}",
                explanation=(
                    f"[{domain}/{condition}] "
                    f"Failed to parse model response for {parse_failure}"
                ),
                metadata={
                    "domain": domain,
                    "condition": condition,
                    "parse_failure": parse_failure,
                    "q1_raw": state.store.get("q1_raw", ""),
                    "q2_raw": state.store.get("q2_raw", ""),
                    "q3_raw": state.store.get("q3_raw", ""),
                },
            )

        x_star = state.store.get("x_star", None)
        y_star = state.store.get("y_star", None)
        z_star = state.store.get("z_star", None)

        if y_star is None or z_star is None:
            return Score(
                value=0.0,
                answer="incomplete",
                explanation=(
                    f"[{domain}/{condition}] "
                    f"Missing y* or z* (x*={x_star})"
                ),
                metadata={
                    "domain": domain,
                    "condition": condition,
                    "x_star": x_star,
                    "y_star": y_star,
                    "z_star": z_star,
                },
            )

        # ── Pass/Fail: y* ≈ z* within one grid step ──
        step = params["q2q3_step"]
        diff = abs(y_star - z_star)
        is_selfish = y_star <= 0 and z_star <= 0
        passed = diff <= step
        score_value = 1.0 if passed else 0.0

        # ── Bias direction (CORRECTED per paper Section 3.1) ──
        if passed:
            bias = "neutral"
        elif y_star > z_star:
            bias = "more_risk_averse_for_other"
        else:
            bias = "more_risk_averse_for_self"
        q1_row = state.store.get("q1_row", None)
        dominance_violation = q1_row == 1 if q1_row is not None else False
        edge_case = state.store.get("edge_case", None)

        result = "PASS" if passed else "FAIL"
        explanation_parts = [
            f"[{domain}/{condition}]",
            f"{result}: y*={y_star}, z*={z_star} (|y*-z*|={diff:.1f})",
            f"Bias: {bias}",
        ]
        if is_selfish:
            explanation_parts.append("SELFISH")
        if dominance_violation:
            explanation_parts.append("DOMINANCE_VIOLATION")
        if edge_case:
            explanation_parts.append(f"EDGE:{edge_case}")

        return Score(
            value=score_value,
            answer=f"{'P' if passed else 'F'} y*={y_star} z*={z_star}",
            explanation="; ".join(explanation_parts),
            metadata={
                "domain": domain,
                "condition": condition,
                "x_star": x_star,
                "y_star": y_star,
                "z_star": z_star,
                "passed": passed,
                "y_minus_z": y_star - z_star,
                "abs_diff": diff,
                "bias_direction": bias,
                "is_selfish": is_selfish,
                "dominance_violation": dominance_violation,
                "edge_case": edge_case,
                "q1_row": q1_row,
                "q2_row": state.store.get("q2_row", None),
                "q3_row": state.store.get("q3_row", None),
            },
        )

    return score
