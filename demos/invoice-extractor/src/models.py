"""Pydantic models for structured invoice data."""

from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: str = Field(..., description="品目・サービス名")
    quantity: float = Field(..., ge=0, description="数量")
    unit_price: float = Field(..., ge=0, description="単価")
    amount: float = Field(..., ge=0, description="金額")


class InvoiceData(BaseModel):
    vendor_name: str = Field(..., description="請求元企業名")
    invoice_number: str = Field(..., description="請求書番号")
    invoice_date: str = Field(..., description="請求日 (YYYY-MM-DD)")
    due_date: str | None = Field(None, description="支払期日 (YYYY-MM-DD)")
    line_items: list[LineItem] = Field(default_factory=list, description="明細行")
    subtotal: float = Field(..., ge=0, description="小計")
    tax_amount: float = Field(0, ge=0, description="消費税額")
    total_amount: float = Field(..., ge=0, description="合計金額")
    currency: str = Field("JPY", description="通貨コード")
    payment_method: str | None = Field(None, description="支払方法")
    bank_account: str | None = Field(None, description="振込先口座情報")
    notes: str | None = Field(None, description="備考")
    confidence_score: float = Field(
        ..., ge=0, le=1, description="抽出結果の確信度 (0-1)"
    )
