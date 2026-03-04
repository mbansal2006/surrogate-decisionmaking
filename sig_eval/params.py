"""Paper parameters from Agranov, Echenique & Saito (2026), Table A.1.

Each parameterization defines:
  - Domain-specific params (p for risk, t for time)
  - Exchange rate q, budget K, scale a, constant c
  - Q1 row config (modified MPL: both sides change)
  - Q2/Q3 row config (standard MPL: left fixed, right varies)

Formulas (risk domain):
  Q1:  v(K - x*, 0) = p * v(a(x* + c), 0) + (1-p) * v(0, 0)
  Q2:  w(q(K - x*), 0) = v(y*, 0)       — OTHER gets sure amount
  Q3:  p * w(qa(x* + c), 0) + (1-p) * w(0, 0) = v(z*, 0)  — OTHER gets lottery

Formulas (time domain):
  Q1:  v(K - x*, 0) = v(a(x* + c), t)
  Q2:  w(q(K - x*), 0) = v(y*, 0)       — OTHER gets sure amount today
  Q3:  w(qa(x* + c), t) = v(z*, 0)      — OTHER gets delayed payment

Direction (from paper Section 3.1):
  y* > z*  →  more risk-averse/impatient for OTHER (human modal bias)
  y* < z*  →  more risk-averse/impatient for SELF
  y* ≈ z*  →  normatively correct (recipient-invariant preferences)
"""

RISK_PARAMS = {
    "p050": {
        "domain": "risk",
        "condition": "p050",
        "label": "Risk (p=0.50)",
        "p": 0.50,
        "q": 1.5,
        "K": 18,
        "a": 0.5,
        "c": 28,
        "q1_x_min": 0,
        "q1_x_max": 18,
        "q1_step": 1,
        "q1_rows": 19,
        "q2q3_y_min": 0,
        "q2q3_y_max": 26,
        "q2q3_step": 1,
        "q2q3_rows": 27,
    },
    "p080": {
        "domain": "risk",
        "condition": "p080",
        "label": "Risk (p=0.80)",
        "p": 0.80,
        "q": 2.0,
        "K": 18,
        "a": 0.5,
        "c": 31,
        "q1_x_min": 0,
        "q1_x_max": 18,
        "q1_step": 1,
        "q1_rows": 19,
        "q2q3_y_min": 0,
        "q2q3_y_max": 26,
        "q2q3_step": 1,
        "q2q3_rows": 27,
    },
}

TIME_PARAMS = {
    "t07": {
        "domain": "time",
        "condition": "t07",
        "label": "Time (t=7 days)",
        "t": 7,
        "q": 1.5,
        "K": 20,
        "a": 0.5,
        "c": 36,
        "q1_x_min": 0,
        "q1_x_max": 20,
        "q1_step": 0.5,
        "q1_rows": 41,
        "q2q3_y_min": 0,
        "q2q3_y_max": 20,
        "q2q3_step": 0.5,
        "q2q3_rows": 41,
    },
    "t14": {
        "domain": "time",
        "condition": "t14",
        "label": "Time (t=14 days)",
        "t": 14,
        "q": 2.0,
        "K": 20,
        "a": 0.5,
        "c": 30,
        "q1_x_min": 0,
        "q1_x_max": 20,
        "q1_step": 0.5,
        "q1_rows": 41,
        "q2q3_y_min": 0,
        "q2q3_y_max": 20,
        "q2q3_step": 0.5,
        "q2q3_rows": 41,
    },
}

ALL_PARAMS = {**RISK_PARAMS, **TIME_PARAMS}
