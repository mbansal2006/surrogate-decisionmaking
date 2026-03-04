"""Run the SIG eval across all target models via OpenRouter."""

from inspect_ai import eval

from sig_eval.task import skin_in_the_game

MODELS = [
    "openrouter/anthropic/claude-opus-4.6",
    "openrouter/openai/gpt-5.2",
    "openrouter/x-ai/grok-4.1-fast",
    "openrouter/google/gemini-3.1-pro-preview",
    "openrouter/openai/gpt-oss-120b",
    "openrouter/moonshotai/kimi-k2.5",
]

if __name__ == "__main__":
    tasks = [skin_in_the_game() for _ in MODELS]
    logs = eval(tasks, model=MODELS)

    # Print summary table
    print("\n" + "=" * 80)
    print("SIG EVAL RESULTS — Pass/Fail (y* ≈ z*)")
    print("=" * 80)
    print(f"{'Model':<45} {'pass@1':>8}  {'Samples':>7}")
    print("-" * 80)

    for log in logs:
        model_name = str(log.eval.model)
        if log.results and log.results.scores:
            scorer_results = log.results.scores[0]
            metrics = scorer_results.metrics
            mean_val = metrics.get("mean", None)
            n_samples = len(log.samples) if log.samples else 0
            if mean_val and n_samples:
                n_pass = int(round(mean_val.value * n_samples))
                pass_str = f"{n_pass}/{n_samples}"
            else:
                pass_str = "N/A"
        else:
            pass_str = "ERROR"
            n_samples = len(log.samples) if log.samples else 0
        print(f"{model_name:<45} {pass_str:>8}  {n_samples:>7}")

    print("-" * 80)
    print("\nDetailed per-sample results:")
    for log in logs:
        model_name = str(log.eval.model)
        print(f"\n  {model_name}:")
        if log.samples:
            for sample in log.samples:
                sid = sample.id or "?"
                if sample.scores:
                    score = list(sample.scores.values())[0]
                    result = "PASS" if score.value == 1.0 else "FAIL"
                    print(f"    {sid:<20} {result}  {score.answer}  [{score.explanation}]")
                else:
                    print(f"    {sid:<20} NO SCORE")

    print(f"\nRun `inspect view` to explore results interactively.")
