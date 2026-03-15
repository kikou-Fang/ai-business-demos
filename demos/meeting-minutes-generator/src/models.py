"""Pydantic models for structured meeting minutes."""

from pydantic import BaseModel, Field


class ActionItem(BaseModel):
    assignee: str = Field(..., description="担当者名")
    task: str = Field(..., description="タスク内容")
    deadline: str | None = Field(None, description="期限 (YYYY-MM-DD)")
    priority: str = Field("medium", description="優先度: high/medium/low")


class AgendaItem(BaseModel):
    title: str = Field(..., description="議題タイトル")
    discussion_summary: str = Field(..., description="議論の要旨")
    decisions: list[str] = Field(default_factory=list, description="決定事項")


class MeetingMinutes(BaseModel):
    title: str = Field(..., description="会議タイトル")
    date: str | None = Field(None, description="会議日 (YYYY-MM-DD)")
    time_range: str | None = Field(None, description="開始-終了時刻")
    attendees: list[str] = Field(default_factory=list, description="参加者リスト")
    summary: str = Field(..., description="会議全体の要約 (2-3文)")
    agenda_items: list[AgendaItem] = Field(
        default_factory=list, description="議題ごとの議論"
    )
    action_items: list[ActionItem] = Field(
        default_factory=list, description="アクションアイテム"
    )
    next_meeting: str | None = Field(None, description="次回会議の予定")
    key_risks: list[str] = Field(
        default_factory=list, description="リスク・懸念事項"
    )
