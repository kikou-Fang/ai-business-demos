# AI Business Solutions — 業務課題解決デモ集

Real-world business problems solved with AI APIs (OpenAI / Anthropic).

## Demos

| # | Demo | Business Problem | API | ROI |
|---|------|-----------------|-----|-----|
| 1 | [Invoice Extractor](./invoice-extractor/) | 請求書の手入力工数 | Claude Vision | 工数95%削減 |
| 2 | [Support Ticket Router](./support-ticket-router/) | CS対応の遅延・属人化 | OpenAI + Anthropic | 応答時間94%短縮 |
| 3 | [Meeting Minutes Generator](./meeting-minutes-generator/) | 議事録作成・共有漏れ | Claude API | 作成時間93%削減 |

## Architecture Principles

- **Structured Output**: Pydanticモデルで型安全にバリデーション
- **Multi-Model**: OpenAI / Anthropic 切替・比較可能
- **Production-Ready**: エラーハンドリング、バッチ処理、CSV/JSON出力対応
- **Cost-Effective**: Sonnet/GPT-4o-miniで十分な精度を実現（1件¥3-5）

## Setup

```bash
# 1. Clone & install
git clone <repo-url>
cd demos

# 2. Set API keys
export ANTHROPIC_API_KEY="sk-ant-..."
export OPENAI_API_KEY="sk-..."

# 3. Install dependencies (per demo)
cd invoice-extractor && pip install -r requirements.txt
```

## Tech Stack

- Python 3.11+
- [Anthropic SDK](https://github.com/anthropics/anthropic-sdk-python) — Claude Sonnet 4.6 / Haiku 4.5
- [OpenAI SDK](https://github.com/openai/openai-python) — GPT-4o / GPT-4o-mini
- Pydantic v2 — Structured output validation
- Pillow — Image processing (Demo 1)
