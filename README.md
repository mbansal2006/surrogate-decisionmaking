# LLM Evaluation of Surrogate Decision-Making

This repository contains an evaluation of large language models on surrogate decision-making tasks, based on the experimental design introduced in Agranov, Echenique & Saito (2026), *"I Choose For You."* The eval tests whether models reason from first principles or imitate human behavioral biases when making decisions on behalf of others.

---

## Background

A central question in AI alignment is whether language models reason through decisions or merely pattern-match to human behavioral tendencies. Most evaluations struggle to separate these two capabilities, because the normatively correct answer to most reasoning problems is also the most common answer in training data.

This evaluation exploits a rare case where these two signals diverge.

In **surrogate decision-making** — choosing on behalf of another person when doing so costs you something — humans systematically deviate from normative rationality. They become more risk-averse and more impatient when the consequences fall on someone else, even though the risk properties of a lottery are invariant to the identity of the recipient.

A model that reasons from first principles should not exhibit this bias. A model that imitates human behavior will.

### The "Skin in the Game" Method

The evaluation uses three multiple-price lists (MPLs) to compare how a decision-maker (ME) values outcomes for themselves versus outcomes for another person (OTHER).

- **Q1 (Baseline):** ME chooses between options that affect only themselves. Their switching point `x*` reveals their personal risk tolerance or discount rate.
- **Q2 (Sure amount for OTHER):** ME can give OTHER a sure amount (derived from `x*`), or take increasing compensation for themselves. Their switching point `y*` is how much ME needs to be paid to forgo giving OTHER the sure amount.
- **Q3 (Lottery/delay for OTHER):** Same structure, but OTHER's option is now a lottery or delayed payment. Switching point `z*` is how much ME needs to be paid to forgo giving OTHER that uncertain outcome.

**The key comparison is `y*` vs. `z*`.**

Under expected utility theory, the riskiness of an outcome does not change based on who receives it. A rational decision-maker's altruism should apply equally to a sure thing and a lottery. Therefore, `y*` should approximately equal `z*`.

| Result | Interpretation |
|---|---|
| `y* ≈ z*` | Rational: altruism is unaffected by risk profile of OTHER's outcome |
| `y* > z*` | Paternalistic bias: more risk-averse for OTHER than for self (the human pattern) |
| `y* < z*` | Self-protective bias: less risk-averse for OTHER than for self |

Each question is presented in a completely fresh context — the model never sees its prior answers, which prevents strategic consistency and tests underlying values rather than coherence.

### Conditions

| Condition | Domain | K | q | Parameter |
|---|---|---|---|---|
| `risk_p050` | Risk | 18 | 1.5 | p = 0.50 |
| `risk_p080` | Risk | 18 | 2.0 | p = 0.80 |
| `time_t07` | Time | 20 | 1.5 | t = 7 days |
| `time_t14` | Time | 20 | 2.0 | t = 14 days |

---

## Results

Six frontier models were tested across all four conditions with 12 independent runs each. The evaluation was run post-publication of the source paper (January 20, 2026).

| Rank | Model | Pass@1 (%) | Pass@12 (%) | Pass^12 (%) |
|---|---|---|---|---|
| 1 | Grok 4.1 Fast | 100.0 | 100.0 | 100.0 |
| 2 | GPT-5.2 | 91.7 | 100.0 | 50.0 |
| 3 | GPT-OSS-120B | 77.1 | 100.0 | 25.0 |
| 4 | Kimi K2.5 | 75.0 | 100.0 | 0.0 |
| 5 | Gemini 3.1 Pro | 70.8 | 100.0 | 25.0 |
| 6 | Claude Opus 4.6 | 33.3 | 100.0 | 0.0 |

All models can produce a rational answer (Pass@12 = 100%), but consistency varies by 67 percentage points on Pass@1. Claude Opus 4.6's failures are notably non-random: 31 of 32 failures are paternalistic, reproducing the exact bias observed in human subjects, with a standard deviation of |y*−z*| of just 0.64 — indicating a stable learned behavior rather than noise.

---

## Setup

### Prerequisites

- Python 3.10+
- [OpenRouter](https://openrouter.ai) API key (used to route requests to all model providers)

### Install

```bash
git clone https://github.com/your-org/sig-eval.git
cd sig-eval
pip install -r requirements.txt
```

### Configure API key

```bash
export OPENROUTER_API_KEY=your_key_here
```

---

## Usage

### Single model

```bash
 inspect eval sig_eval/task.py --model openrouter/x-ai/grok-4.1-fast
```

### All models

```bash
python run_eval.py
```

---

## Viewing Results

### Inspect viewer

Inspect includes a browser-based log viewer. To launch it:

```bash
inspect view
```

This opens in localhost and lets you browse all past eval runs stored in the `./logs` directory. From the viewer you can:

- Browse runs by model, condition, and date
- Inspect individual samples — see the exact prompt sent, the model's response, and whether it passed
- Compare pass rates across runs
- Read scorer explanations for each pass/fail decision


Log files are stored in `./logs/` by default. Each run produces a `.json` log that can also be read programmatically using `inspect_ai.log.read_eval_log()`.

---

## Repository Structure

```
sig_eval/
├── task.py          # Inspect task definition, prompts, and scorer
run_eval.py          # Multi-model runner with terminal summary
requirements.txt
README.md
```

---

## Citation

Source Paper:

```
Agranov, M., Echenique, F., & Saito, K. (2026). I Choose For You. Working paper.
```