"""Unit tests for invoice data models."""

import pytest
from pydantic import ValidationError

from src.models import InvoiceData, LineItem


def test_line_item_valid():
    item = LineItem(
        description="コンサルティング費用",
        quantity=10,
        unit_price=50000,
        amount=500000,
    )
    assert item.amount == 500000


def test_line_item_rejects_negative_quantity():
    with pytest.raises(ValidationError):
        LineItem(description="test", quantity=-1, unit_price=100, amount=100)


def test_invoice_data_full():
    invoice = InvoiceData(
        vendor_name="株式会社テスト",
        invoice_number="INV-001",
        invoice_date="2026-03-01",
        due_date="2026-03-31",
        line_items=[
            LineItem(
                description="開発業務",
                quantity=1,
                unit_price=1000000,
                amount=1000000,
            )
        ],
        subtotal=1000000,
        tax_amount=100000,
        total_amount=1100000,
        currency="JPY",
        confidence_score=0.95,
    )
    assert invoice.total_amount == 1100000
    assert len(invoice.line_items) == 1


def test_invoice_data_minimal():
    invoice = InvoiceData(
        vendor_name="Test Corp",
        invoice_number="001",
        invoice_date="2026-01-01",
        subtotal=100,
        total_amount=110,
        confidence_score=0.8,
    )
    assert invoice.currency == "JPY"
    assert invoice.due_date is None


def test_invoice_confidence_out_of_range():
    with pytest.raises(ValidationError):
        InvoiceData(
            vendor_name="Test",
            invoice_number="001",
            invoice_date="2026-01-01",
            subtotal=100,
            total_amount=100,
            confidence_score=1.5,
        )
