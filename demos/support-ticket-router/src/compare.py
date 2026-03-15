"""Compare ticket classification across multiple AI models.

Usage:
    python src/compare.py sample_data/tickets.json --output comparison.json
"""

import argparse
import json
import sys
import time
from pathlib import Path

import anthropic
import openai

from router import analyze_with_anthropic, analyze_with_openai

MODELS = {
    "anthropic": [
        ("claude-sonnet-4-6-20250514", "Claude Sonnet 4.6"),
        ("claude-haiku-4-5-20251001", "Claude Haiku 4.5"),
    ],
    "openai": [
        ("gpt-4o", "GPT-4o"),
        ("gpt-4o-mini", "GPT-4o Mini"),
    ],
}


def compare_models(tickets_path: Path) -> dict:
    """Run the same tickets through all available models and compare results."""
    tickets = json.loads(tickets_path.read_text(encoding="utf-8"))
    anthropic_client = anthropic.Anthropic()
    openai_client = openai.OpenAI()

    comparison = {"tickets": [], "summary": {}}

    for ticket in tickets:
        text = ticket.get("text", ticket.get("body", ""))
        tid = ticket.get("id", "unknown")
        print(f"\n{'='*50}")
        print(f"Ticket: {tid}")
        print(f"Text: {text[:80]}...")

        ticket_results = {"ticket_id": tid, "text": text[:200], "models": {}}

        for model_id, model_name in MODELS["anthropic"]:
            try:
                start = time.time()
                result = analyze_with_anthropic(anthropic_client, text, model=model_id)
                elapsed = time.time() - start
                ticket_results["models"][model_name] = {
                    "category": result.classification.category.value,
                    "priority": result.classification.priority.value,
                    "sentiment": result.classification.sentiment.value,
                    "escalation": result.escalation_needed,
                    "latency_ms": int(elapsed * 1000),
                }
                print(
                    f"  {model_name}: {result.classification.category.value} "
                    f"[{result.classification.priority.value}] ({elapsed:.1f}s)"
                )
            except Exception as e:
                ticket_results["models"][model_name] = {"error": str(e)}
                print(f"  {model_name}: ERROR - {e}")

        for model_id, model_name in MODELS["openai"]:
            try:
                start = time.time()
                result = analyze_with_openai(openai_client, text, model=model_id)
                elapsed = time.time() - start
                ticket_results["models"][model_name] = {
                    "category": result.classification.category.value,
                    "priority": result.classification.priority.value,
                    "sentiment": result.classification.sentiment.value,
                    "escalation": result.escalation_needed,
                    "latency_ms": int(elapsed * 1000),
                }
                print(
                    f"  {model_name}: {result.classification.category.value} "
                    f"[{result.classification.priority.value}] ({elapsed:.1f}s)"
                )
            except Exception as e:
                ticket_results["models"][model_name] = {"error": str(e)}
                print(f"  {model_name}: ERROR - {e}")

        comparison["tickets"].append(ticket_results)

    # Generate agreement summary
    all_model_names = [m[1] for models in MODELS.values() for m in models]
    agreement_count = 0
    total_count = 0
    for t in comparison["tickets"]:
        categories = [
            t["models"][m]["category"]
            for m in all_model_names
            if m in t["models"] and "category" in t["models"][m]
        ]
        if len(categories) >= 2:
            total_count += 1
            if len(set(categories)) == 1:
                agreement_count += 1

    comparison["summary"] = {
        "total_tickets": len(tickets),
        "models_compared": all_model_names,
        "category_agreement_rate": (
            f"{agreement_count/total_count:.0%}" if total_count else "N/A"
        ),
    }
    return comparison


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-Model Ticket Comparison")
    parser.add_argument("input", help="Tickets JSON file")
    parser.add_argument("--output", "-o", help="Output file")
    args = parser.parse_args()

    result = compare_models(Path(args.input))
    output_str = json.dumps(result, ensure_ascii=False, indent=2)

    if args.output:
        Path(args.output).write_text(output_str, encoding="utf-8")
        print(f"\nComparison saved: {args.output}")
    else:
        print(output_str)

    print(f"\nAgreement rate: {result['summary']['category_agreement_rate']}")


if __name__ == "__main__":
    main()
