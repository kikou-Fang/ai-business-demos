"""Support ticket classifier and response generator.

Usage:
    python src/router.py --provider anthropic "チケット本文"
    python src/router.py --input tickets.json --output results.json
"""

import argparse
import json
import sys
from pathlib import Path

import anthropic
import openai
from pydantic import ValidationError

from models import TicketAnalysis

SYSTEM_PROMPT = """\
You are an expert customer support routing system. Analyze the support ticket and return a JSON object.

Categories: authentication, billing, bug_report, feature_request, account_management, general_inquiry, technical_support, cancellation

Priority rules:
- critical: service outage, data loss, security breach
- high: cannot use core features, payment issues, frustrated customer
- medium: non-blocking issues, general questions
- low: feature requests, nice-to-haves

Return JSON with these fields:
- classification: {category, subcategory, priority, sentiment, language}
- suggested_response: A professional, empathetic reply in the SAME LANGUAGE as the ticket
- escalation_needed: boolean (true for critical/security/legal issues)
- estimated_resolution_time: string (e.g. "15min", "1hour", "1day")
- internal_notes: string (agent-facing context, in English)
- model_used: will be filled by the system

Return ONLY the JSON object, no markdown fences.
"""


def analyze_with_anthropic(
    client: anthropic.Anthropic, ticket_text: str, model: str = "claude-sonnet-4-6-20250514"
) -> TicketAnalysis:
    """Analyze a ticket using Anthropic Claude."""
    response = client.messages.create(
        model=model,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": ticket_text}],
    )
    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    data = json.loads(raw)
    data["model_used"] = model
    return TicketAnalysis(**data)


def analyze_with_openai(
    client: openai.OpenAI, ticket_text: str, model: str = "gpt-4o"
) -> TicketAnalysis:
    """Analyze a ticket using OpenAI."""
    response = client.chat.completions.create(
        model=model,
        max_tokens=1024,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": ticket_text},
        ],
    )
    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    data = json.loads(raw)
    data["model_used"] = model
    return TicketAnalysis(**data)


def analyze_ticket(
    ticket_text: str, provider: str = "anthropic", ticket_id: str | None = None
) -> TicketAnalysis:
    """Route ticket analysis to the specified provider."""
    if provider == "anthropic":
        client = anthropic.Anthropic()
        result = analyze_with_anthropic(client, ticket_text)
    elif provider == "openai":
        client = openai.OpenAI()
        result = analyze_with_openai(client, ticket_text)
    else:
        raise ValueError(f"Unsupported provider: {provider}")

    if ticket_id:
        result.ticket_id = ticket_id
    return result


def process_batch(input_path: Path, provider: str) -> list[dict]:
    """Process a batch of tickets from a JSON file."""
    tickets = json.loads(input_path.read_text(encoding="utf-8"))
    results = []
    for i, ticket in enumerate(tickets):
        text = ticket.get("text", ticket.get("body", ""))
        tid = ticket.get("id", f"TK-{i+1:04d}")
        print(f"Processing {tid}...", end=" ", flush=True)
        try:
            analysis = analyze_ticket(text, provider=provider, ticket_id=tid)
            results.append(analysis.model_dump())
            print(
                f"→ {analysis.classification.category.value} "
                f"[{analysis.classification.priority.value}]"
            )
        except (json.JSONDecodeError, ValidationError) as e:
            print(f"FAILED: {e}")
            results.append({"ticket_id": tid, "error": str(e)})
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Support Ticket Router")
    parser.add_argument("text", nargs="?", help="Ticket text (for single analysis)")
    parser.add_argument(
        "--provider",
        choices=["anthropic", "openai"],
        default="anthropic",
        help="AI provider",
    )
    parser.add_argument("--input", "-i", help="Input JSON file for batch processing")
    parser.add_argument("--output", "-o", help="Output file path")
    args = parser.parse_args()

    if args.input:
        results = process_batch(Path(args.input), args.provider)
        output_str = json.dumps(results, ensure_ascii=False, indent=2)
    elif args.text:
        analysis = analyze_ticket(args.text, provider=args.provider)
        output_str = analysis.model_dump_json(indent=2)
    else:
        print("Error: provide ticket text or --input file", file=sys.stderr)
        sys.exit(1)

    if args.output:
        Path(args.output).write_text(output_str, encoding="utf-8")
        print(f"Results saved: {args.output}")
    else:
        print(output_str)


if __name__ == "__main__":
    main()
