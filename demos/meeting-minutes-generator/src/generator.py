"""Meeting minutes generator using Claude API.

Usage:
    python src/generator.py <transcript_file> [--format json|markdown] [--detail brief|standard|detailed]
"""

import argparse
import json
import sys
from pathlib import Path

import anthropic
from pydantic import ValidationError

from models import MeetingMinutes

DETAIL_LEVELS = {
    "brief": "Keep the summary very concise. 1-2 sentences per agenda item. Only essential action items.",
    "standard": "Balanced detail level. Key discussion points and all action items with deadlines.",
    "detailed": "Comprehensive coverage. Include specific quotes, all discussion points, nuanced decisions, and context for each action item.",
}

SYSTEM_PROMPT = """\
You are an expert meeting secretary. Given a meeting transcript or notes, produce structured meeting minutes.

Extract:
1. Meeting metadata (title, date, time, attendees)
2. Each agenda item with discussion summary and decisions made
3. All action items with assignee, task description, and deadline
4. Next meeting info if mentioned
5. Key risks or concerns raised

Rules:
- Infer attendee names from the conversation context
- Dates should be in YYYY-MM-DD format
- Action items MUST have an assignee (use "TBD" if unclear)
- Write in the SAME LANGUAGE as the transcript
- Focus on decisions and outcomes, not play-by-play
"""


def generate_minutes(
    client: anthropic.Anthropic,
    transcript: str,
    detail: str = "standard",
) -> MeetingMinutes:
    """Generate structured meeting minutes from transcript text."""
    detail_instruction = DETAIL_LEVELS[detail]
    prompt = f"Detail level: {detail_instruction}\n\nTranscript:\n{transcript}\n\nReturn ONLY a JSON object matching the schema, no markdown fences."

    response = client.messages.create(
        model="claude-sonnet-4-6-20250514",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    data = json.loads(raw)
    return MeetingMinutes(**data)


def to_markdown(minutes: MeetingMinutes) -> str:
    """Convert MeetingMinutes to a Markdown document."""
    lines = [f"# {minutes.title}"]

    meta_parts = []
    if minutes.date:
        meta_parts.append(f"**日時**: {minutes.date}")
        if minutes.time_range:
            meta_parts[-1] += f" {minutes.time_range}"
    if minutes.attendees:
        meta_parts.append(f"**参加者**: {', '.join(minutes.attendees)}")
    if meta_parts:
        lines.append("\n".join(meta_parts))

    lines.append(f"\n## 要約\n{minutes.summary}")

    if minutes.agenda_items:
        lines.append("\n## 議題と議論")
        for i, item in enumerate(minutes.agenda_items, 1):
            lines.append(f"\n### {i}. {item.title}")
            lines.append(item.discussion_summary)
            if item.decisions:
                lines.append("\n**決定事項:**")
                for d in item.decisions:
                    lines.append(f"- {d}")

    if minutes.action_items:
        lines.append("\n## アクションアイテム")
        lines.append("| 担当 | タスク | 期限 | 優先度 |")
        lines.append("|------|--------|------|--------|")
        for ai in minutes.action_items:
            deadline = ai.deadline or "未定"
            lines.append(f"| {ai.assignee} | {ai.task} | {deadline} | {ai.priority} |")

    if minutes.key_risks:
        lines.append("\n## リスク・懸念事項")
        for risk in minutes.key_risks:
            lines.append(f"- {risk}")

    if minutes.next_meeting:
        lines.append(f"\n## 次回予定\n{minutes.next_meeting}")

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Meeting Minutes Generator")
    parser.add_argument("input", help="Transcript text file")
    parser.add_argument(
        "--format", choices=["json", "markdown"], default="markdown", help="Output format"
    )
    parser.add_argument(
        "--detail",
        choices=["brief", "standard", "detailed"],
        default="standard",
        help="Detail level",
    )
    parser.add_argument("--output", "-o", help="Output file path")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.is_file():
        print(f"Error: {input_path} not found", file=sys.stderr)
        sys.exit(1)

    transcript = input_path.read_text(encoding="utf-8")
    client = anthropic.Anthropic()

    try:
        minutes = generate_minutes(client, transcript, detail=args.detail)
    except (json.JSONDecodeError, ValidationError) as e:
        print(f"Error parsing response: {e}", file=sys.stderr)
        sys.exit(1)

    if args.format == "markdown":
        output_str = to_markdown(minutes)
    else:
        output_str = minutes.model_dump_json(indent=2)

    if args.output:
        Path(args.output).write_text(output_str, encoding="utf-8")
        print(f"Minutes saved: {args.output}")
    else:
        print(output_str)


if __name__ == "__main__":
    main()
