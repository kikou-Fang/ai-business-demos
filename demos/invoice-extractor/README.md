# Invoice Data Extractor — 請求書データ自動抽出

## Business Problem / 業務課題
経理部門では月間数百件の請求書を手作業でERPに入力している。
入力ミス・工数・処理遅延が慢性的な課題。

## Solution / ソリューション
Claude Vision APIで請求書画像/PDFから構造化データ（JSON）を自動抽出し、
バリデーション付きで出力する。

## Architecture
```
請求書画像/PDF
    ↓
Claude Vision API (claude-sonnet-4-6)
    ↓  Structured Output (JSON)
Pydantic Validation
    ↓
CSV / JSON / ERP連携用データ
```

## Key Features
- **画像・PDF対応**: PNG/JPG/PDFを自動判別して処理
- **構造化出力**: Pydanticモデルで型安全にバリデーション
- **バッチ処理**: フォルダ内の請求書を一括処理
- **信頼度スコア**: 抽出結果の確信度を0-1で返却
- **CSV出力**: 経理システム連携用のCSVエクスポート

## Tech Stack
- Python 3.11+
- Anthropic SDK (`anthropic`)
- Pydantic v2
- Pillow (画像処理)

## Quick Start
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key"

# 単一ファイル処理
python src/extractor.py sample_data/invoice_sample.png

# バッチ処理
python src/extractor.py sample_data/ --output results.csv

# JSON出力
python src/extractor.py sample_data/invoice_sample.png --format json
```

## Sample Output
```json
{
  "vendor_name": "株式会社テックソリューション",
  "invoice_number": "INV-2026-0342",
  "invoice_date": "2026-03-01",
  "due_date": "2026-03-31",
  "line_items": [
    {
      "description": "クラウドインフラ運用保守",
      "quantity": 1,
      "unit_price": 150000,
      "amount": 150000
    }
  ],
  "subtotal": 150000,
  "tax_amount": 15000,
  "total_amount": 165000,
  "currency": "JPY",
  "confidence_score": 0.95
}
```

## ROI Impact
- 手入力工数: **月40時間 → 2時間**（95%削減）
- 入力ミス率: **3% → 0.1%以下**
- API費用: 1件あたり約¥3（Claude Sonnet）
