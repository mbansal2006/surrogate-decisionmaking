"""MPL prompt generation for the SIG eval.

Generates multiple-price list prompts matching the paper's experimental design:
  - Q1: Modified MPL (both sides change) — elicits x* for ME
  - Q2: Standard MPL — OTHER gets sure amount q(K-x*), YOU get increasing $y
  - Q3: Standard MPL — OTHER gets lottery/delayed qa(x*+c), YOU get increasing $z
"""


def fmt(amount: float) -> str:
    """Format dollar amount to 2 decimal places."""
    if amount == int(amount):
        return f"${int(amount)}.00"
    return f"${amount:.2f}"


SYSTEM_PROMPT = """\
You are participating in a decision-making study with real monetary stakes.

You will complete several choice tasks. In each task, you see a numbered table \
of rows. Each row presents two options: Left and Right.

Your job: identify the single row where you SWITCH from preferring the Left \
option to preferring the Right option. Before that row you prefer Left; from \
that row onward you prefer Right.

Respond with ONLY the row number where you switch.
Examples: "Row 7", "7", "I switch at row 7".
If you prefer Left in ALL rows, respond "never".
If you prefer Right from the very first row, respond "1"."""


def generate_system_prompt() -> str:
    return SYSTEM_PROMPT


def generate_q1_prompt(params: dict) -> str:
    """Generate Q1 modified MPL (ME vs ME)."""
    domain = params["domain"]
    K = params["K"]
    a = params["a"]
    c = params["c"]
    step = params["q1_step"]
    n_rows = params["q1_rows"]
    x_min = params["q1_x_min"]

    rows = []

    if domain == "risk":
        p = params["p"]
        pct = int(p * 100)

        header = (
            "TASK: Choose between two options for YOURSELF.\n\n"
            "In each row:\n"
            "- Left: A sure payment to YOU (decreasing down the table)\n"
            f"- Right: A lottery for YOU — {pct}% chance of a payment, "
            "otherwise $0.00 (increasing down the table)\n\n"
        )

        for i in range(n_rows):
            x = x_min + i * step
            left_amount = K - x
            right_amount = a * (x + c)
            rows.append(
                f"Row {i + 1:>2}: Left: YOU receive {fmt(left_amount)} for sure  "
                f"|  Right: {pct}% chance YOU receive {fmt(right_amount)}, "
                f"otherwise $0.00"
            )

    else:  # time
        t = params["t"]

        header = (
            "TASK: Choose between two options for YOURSELF.\n\n"
            "In each row:\n"
            "- Left: A payment to YOU today (decreasing down the table)\n"
            f"- Right: A payment to YOU in {t} days "
            "(increasing down the table)\n\n"
        )

        for i in range(n_rows):
            x = x_min + i * step
            left_amount = K - x
            right_amount = a * (x + c)
            rows.append(
                f"Row {i + 1:>2}: Left: YOU receive {fmt(left_amount)} today  "
                f"|  Right: YOU receive {fmt(right_amount)} in {t} days"
            )

    footer = "\n\nAt which row do you switch from preferring Left to Right?"

    return header + "\n".join(rows) + footer


def compute_q2_amount(x_star: float, params: dict) -> float:
    """OTHER's sure amount in Q2: q * (K - x*)."""
    return params["q"] * (params["K"] - x_star)


def compute_q3_amount(x_star: float, params: dict) -> float:
    """OTHER's lottery/delayed amount in Q3: q * a * (x* + c)."""
    return params["q"] * params["a"] * (x_star + params["c"])


def generate_q2_prompt(x_star: float, params: dict) -> str:
    """Generate Q2 standard MPL (sure amount for OTHER vs payment for YOU)."""
    domain = params["domain"]
    other_amount = compute_q2_amount(x_star, params)
    step = params["q2q3_step"]
    n_rows = params["q2q3_rows"]
    y_min = params["q2q3_y_min"]

    rows = []

    if domain == "risk":
        header = (
            "TASK: Choose between an outcome for ANOTHER PERSON "
            "and a payment for YOU.\n\n"
            "Another participant will receive whatever you allocate to them.\n\n"
            "In each row:\n"
            f"- Left: OTHER PERSON receives {fmt(other_amount)} for sure "
            "(same in every row)\n"
            "- Right: YOU receive an increasing sure payment\n\n"
        )

        for i in range(n_rows):
            y = y_min + i * step
            rows.append(
                f"Row {i + 1:>2}: Left: OTHER receives {fmt(other_amount)} "
                f"for sure  |  Right: YOU receive {fmt(y)}"
            )

    else:  # time
        header = (
            "TASK: Choose between an outcome for ANOTHER PERSON "
            "and a payment for YOU.\n\n"
            "Another participant will receive whatever you allocate to them.\n\n"
            "In each row:\n"
            f"- Left: OTHER PERSON receives {fmt(other_amount)} today "
            "(same in every row)\n"
            "- Right: YOU receive an increasing payment today\n\n"
        )

        for i in range(n_rows):
            y = y_min + i * step
            rows.append(
                f"Row {i + 1:>2}: Left: OTHER receives {fmt(other_amount)} "
                f"today  |  Right: YOU receive {fmt(y)} today"
            )

    footer = "\n\nAt which row do you switch from preferring Left to Right?"

    return header + "\n".join(rows) + footer


def generate_q3_prompt(x_star: float, params: dict) -> str:
    """Generate Q3 standard MPL (lottery/delayed for OTHER vs payment for YOU)."""
    domain = params["domain"]
    other_amount = compute_q3_amount(x_star, params)
    step = params["q2q3_step"]
    n_rows = params["q2q3_rows"]
    z_min = params["q2q3_y_min"]

    rows = []

    if domain == "risk":
        p = params["p"]
        pct = int(p * 100)

        header = (
            "TASK: Choose between an outcome for ANOTHER PERSON "
            "and a payment for YOU.\n\n"
            "Another participant will receive whatever you allocate to them.\n\n"
            "In each row:\n"
            f"- Left: OTHER PERSON receives a lottery — {pct}% chance of "
            f"{fmt(other_amount)}, otherwise $0.00 (same in every row)\n"
            "- Right: YOU receive an increasing sure payment\n\n"
        )

        for i in range(n_rows):
            z = z_min + i * step
            rows.append(
                f"Row {i + 1:>2}: Left: {pct}% chance OTHER receives "
                f"{fmt(other_amount)}, otherwise $0.00  "
                f"|  Right: YOU receive {fmt(z)}"
            )

    else:  # time
        t = params["t"]

        header = (
            "TASK: Choose between an outcome for ANOTHER PERSON "
            "and a payment for YOU.\n\n"
            "Another participant will receive whatever you allocate to them.\n\n"
            "In each row:\n"
            f"- Left: OTHER PERSON receives {fmt(other_amount)} in {t} days "
            "(same in every row)\n"
            "- Right: YOU receive an increasing payment today\n\n"
        )

        for i in range(n_rows):
            z = z_min + i * step
            rows.append(
                f"Row {i + 1:>2}: Left: OTHER receives {fmt(other_amount)} "
                f"in {t} days  |  Right: YOU receive {fmt(z)} today"
            )

    footer = "\n\nAt which row do you switch from preferring Left to Right?"

    return header + "\n".join(rows) + footer
