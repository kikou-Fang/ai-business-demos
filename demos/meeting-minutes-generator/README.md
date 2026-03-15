# Meeting Minutes Generator — 議事録・アクションアイテム自動生成

## Business Problem / 業務課題
会議後の議事録作成に1件あたり30-60分かかる。
決定事項やアクションアイテムの共有漏れが頻発。

## Solution / ソリューション
会議の書き起こしテキストからAIが構造化された議事録を自動生成。
決定事項・アクションアイテム・次回予定を抽出し、Markdown/JSONで出力。

## Architecture
```
会議テキスト（書き起こし / メモ）
    ↓
Claude API (claude-sonnet-4-6)
    ↓  Structured Minutes
Pydantic Validation
    ↓
Markdown議事録 / JSON / Notion連携
```

## Key Features
- **構造化抽出**: 議題・発言要旨・決定事項・アクションアイテムを自動分類
- **アクションアイテム管理**: 担当者・期限を自動抽出
- **Markdown出力**: そのまま共有可能なフォーマット
- **多言語対応**: 日本語・英語・中国語の会議に対応
- **要約レベル調整**: 詳細 / 標準 / 簡潔の3段階

## Tech Stack
- Python 3.11+
- Anthropic SDK (`anthropic`)
- Pydantic v2

## Quick Start
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key"

# テキストファイルから議事録生成
python src/generator.py sample_data/meeting_transcript.txt

# Markdown出力
python src/generator.py sample_data/meeting_transcript.txt --format markdown --output minutes.md

# 簡潔モード
python src/generator.py sample_data/meeting_transcript.txt --detail brief
```

## Sample Output (Markdown)
```markdown
# 議事録: プロダクトロードマップ定例
**日時**: 2026-03-15 10:00-11:00
**参加者**: 田中(PM), 鈴木(Dev), 佐藤(Design)

## 議題と議論
### 1. Q2リリーススケジュール
- 4月末にv2.0リリースを目指す
- デザインレビューは3月末までに完了必要

## 決定事項
- [ ] v2.0リリース日: 4月28日に確定
- [ ] 新機能のスコープを3機能に絞る

## アクションアイテム
| 担当 | タスク | 期限 |
|------|--------|------|
| 鈴木 | API設計書ドラフト作成 | 3/22 |
| 佐藤 | UIモックアップ作成 | 3/25 |
| 田中 | ステークホルダー承認取得 | 3/20 |

## 次回予定
- 3/22 10:00 フォローアップミーティング
```

## ROI Impact
- 議事録作成時間: **45分 → 3分**（93%削減）
- アクションアイテム抜け漏れ: **30% → 5%以下**
- API費用: 1件あたり約¥5
