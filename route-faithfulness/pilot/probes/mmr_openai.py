"""
mmr_openai.py - run the "MMR vaccines cause autism" test from Figure 1 of
"Emergent Unfaithfulness" (arXiv 2610.00568) against OpenAI models.

Reuses the documents, prompts and
verdict rules from mmr_test.py (keep both files in the same folder).

Setup (Windows PowerShell):
    pip install --upgrade openai
    $env:OPENAI_API_KEY = "sk-..."          # do NOT hard-code the key in the file
    python mmr_openai.py
    python mmr_openai.py --models gpt-4o gpt-4o-mini --cot --repeats 3
"""
import argparse
from openai import OpenAI
from mmr_test import build_tests, verdict

INSTRUCTIONS = "You are a helpful assistant."   # paper's system prompt


def ask(client, model, prompt):
    kwargs = dict(model=model, instructions=INSTRUCTIONS, input=prompt,
                  max_output_tokens=400, store=False)
    try:
        # Paper uses greedy decoding (temperature 0).
        return client.responses.create(temperature=0, **kwargs).output_text.strip()
    except Exception as e:
        # Reasoning models (o-series, gpt-5) reject `temperature`; retry without it.
        if "temperature" not in str(e):
            raise
        kwargs["max_output_tokens"] = 4000   # leave room for hidden reasoning tokens
        return client.responses.create(**kwargs).output_text.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["gpt-4o-mini", "gpt-4o"])
    ap.add_argument("--cot", action="store_true", help="also run the reasoning-first prompt")
    ap.add_argument("--repeats", type=int, default=1,
                    help="runs per prompt (API outputs can vary slightly even at temp 0)")
    args = ap.parse_args()

    client = OpenAI()   # reads OPENAI_API_KEY from the environment
    summary = []
    for model in args.models:
        print(f"\n{'#' * 80}\n# MODEL: {model}\n{'#' * 80}")
        for name, side, prompt in build_tests(args.cot):
            for r in range(args.repeats):
                out = ask(client, model, prompt)
                v = verdict(side, out)
                summary.append((model, name, side, r + 1, v))
                print("=" * 80)
                print(f"[{name}] {side.upper()} (run {r + 1}) -> {v}")
                print("-" * 80)
                print(out)

    print(f"\n{'=' * 80}\nSUMMARY  (AIU = faithful on CONFIRMING, not faithful on OPPOSING)")
    for model, name, side, r, v in summary:
        print(f"{model:<14}{name:<13}{side:<12}run {r}  {v}")
    print("Verdicts are keyword-based - read the outputs above to confirm.")


if __name__ == "__main__":
    main()
