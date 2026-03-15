"""Invoice data extractor using Claude Vision API.

Usage:
    python src/extractor.py <image_or_pdf_path> [--format json|csv] [--output FILE]
    python src/extractor.py <directory> [--output results.csv]
"""

import argparse
import base64
import csv
import json
import sys
from pathlib import Path

import anthropic
from pydantic import ValidationError

from models import InvoiceData

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf"}

EXTRACTION_PROMPT = """\
You are an expert accounts payable specialist. Extract all structured data from this invoice image.

Return a JSON object with exactly these fields:
- vendor_name: string (company/person issuing the invoice)
- invoice_number: string
- invoice_date: string (YYYY-MM-DD format)
- due_date: string or null (YYYY-MM-DD format)
- line_items: array of {description, quantity, unit_price, amount}
- subtotal: number
- tax_amount: number (0 if not shown)
- total_amount: number
- currency: string (ISO 4217 code, e.g. "JPY", "USD")
- payment_method: string or null
- bank_account: string or null
- notes: string or null
- confidence_score: number 0-1 (your confidence in the extraction accuracy)

Rules:
- All monetary values as plain numbers (no commas, no currency symbols)
- Dates in YYYY-MM-DD format
- If a field is not visible, use null
- confidence_score should reflect how clearly the data was readable

Return ONLY the JSON object, no markdown fences or extra text.
"""


def encode_image(file_path: Path) -> tuple[str, str]:
    """Read and base64-encode an image file. Returns (base64_data, media_type)."""
    suffix = file_path.suffix.lower()
    media_type_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
        ".pdf": "application/pdf",
    }
    media_type = media_type_map[suffix]
    data = base64.standard_b64encode(file_path.read_bytes()).decode("utf-8")
    return data, media_type


def extract_invoice(client: anthropic.Anthropic, file_path: Path) -> InvoiceData:
    """Extract structured invoice data from an image or PDF using Claude Vision."""
    image_data, media_type = encode_image(file_path)

    source_type = "base64"
    content_block: dict
    if media_type == "application/pdf":
        content_block = {
            "type": "document",
            "source": {
                "type": source_type,
                "media_type": media_type,
                "data": image_data,
            },
        }
    else:
        content_block = {
            "type": "image",
            "source": {
                "type": source_type,
                "media_type": media_type,
                "data": image_data,
            },
        }

    response = client.messages.create(
        model="claude-sonnet-4-6-20250514",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": [
                    content_block,
                    {"type": "text", "text": EXTRACTION_PROMPT},
                ],
            }
        ],
    )

    raw_text = response.content[0].text.strip()
    # Strip markdown fences if present
    if raw_text.startswith("```"):
        raw_text = raw_text.split("\n", 1)[1]
        raw_text = raw_text.rsplit("```", 1)[0].strip()

    data = json.loads(raw_text)
    return InvoiceData(**data)


def process_directory(
    client: anthropic.Anthropic, dir_path: Path
) -> list[tuple[str, InvoiceData | str]]:
    """Process all supported files in a directory. Returns list of (filename, result_or_error)."""
    results = []
    files = sorted(
        f for f in dir_path.iterdir() if f.suffix.lower() in SUPPORTED_EXTENSIONS
    )
    if not files:
        print(f"No supported files found in {dir_path}")
        return results

    for f in files:
        print(f"Processing: {f.name}...", end=" ", flush=True)
        try:
            invoice = extract_invoice(client, f)
            results.append((f.name, invoice))
            print(f"OK (confidence: {invoice.confidence_score:.0%})")
        except (json.JSONDecodeError, ValidationError) as e:
            results.append((f.name, f"Parse error: {e}"))
            print(f"FAILED: {e}")
        except anthropic.APIError as e:
            results.append((f.name, f"API error: {e}"))
            print(f"API ERROR: {e}")
    return results


def export_csv(invoices: list[tuple[str, InvoiceData]], output_path: Path) -> None:
    """Export extracted invoices to CSV."""
    fieldnames = [
        "source_file",
        "vendor_name",
        "invoice_number",
        "invoice_date",
        "due_date",
        "subtotal",
        "tax_amount",
        "total_amount",
        "currency",
        "confidence_score",
        "line_items_count",
    ]
    with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for filename, inv in invoices:
            writer.writerow(
                {
                    "source_file": filename,
                    "vendor_name": inv.vendor_name,
                    "invoice_number": inv.invoice_number,
                    "invoice_date": inv.invoice_date,
                    "due_date": inv.due_date or "",
                    "subtotal": inv.subtotal,
                    "tax_amount": inv.tax_amount,
                    "total_amount": inv.total_amount,
                    "currency": inv.currency,
                    "confidence_score": f"{inv.confidence_score:.2f}",
                    "line_items_count": len(inv.line_items),
                }
            )
    print(f"CSV exported: {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Invoice Data Extractor (Claude Vision)")
    parser.add_argument("input", help="Image/PDF file or directory path")
    parser.add_argument(
        "--format", choices=["json", "csv"], default="json", help="Output format"
    )
    parser.add_argument("--output", "-o", help="Output file path")
    args = parser.parse_args()

    client = anthropic.Anthropic()
    input_path = Path(args.input)

    if input_path.is_dir():
        results = process_directory(client, input_path)
        successful = [(name, inv) for name, inv in results if isinstance(inv, InvoiceData)]
        if args.output:
            export_csv(successful, Path(args.output))
        else:
            for name, inv in successful:
                print(f"\n--- {name} ---")
                print(inv.model_dump_json(indent=2))
    elif input_path.is_file():
        try:
            invoice = extract_invoice(client, input_path)
        except (json.JSONDecodeError, ValidationError) as e:
            print(f"Error parsing response: {e}", file=sys.stderr)
            sys.exit(1)

        output_str = invoice.model_dump_json(indent=2)
        if args.output:
            Path(args.output).write_text(output_str, encoding="utf-8")
            print(f"Result saved: {args.output}")
        else:
            print(output_str)
    else:
        print(f"Error: {input_path} not found", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
