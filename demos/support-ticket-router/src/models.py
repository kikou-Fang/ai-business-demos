"""Pydantic models for ticket classification."""

from enum import Enum

from pydantic import BaseModel, Field


class Category(str, Enum):
    AUTHENTICATION = "authentication"
    BILLING = "billing"
    BUG_REPORT = "bug_report"
    FEATURE_REQUEST = "feature_request"
    ACCOUNT_MANAGEMENT = "account_management"
    GENERAL_INQUIRY = "general_inquiry"
    TECHNICAL_SUPPORT = "technical_support"
    CANCELLATION = "cancellation"


class Priority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Sentiment(str, Enum):
    ANGRY = "angry"
    FRUSTRATED = "frustrated"
    NEUTRAL = "neutral"
    SATISFIED = "satisfied"


class Classification(BaseModel):
    category: Category
    subcategory: str = Field(..., description="More specific sub-category")
    priority: Priority
    sentiment: Sentiment
    language: str = Field(..., description="Detected language code (e.g. ja, en, zh)")


class TicketAnalysis(BaseModel):
    ticket_id: str | None = Field(None, description="Original ticket ID if provided")
    classification: Classification
    suggested_response: str = Field(..., description="Draft reply for the customer")
    escalation_needed: bool = Field(
        ..., description="Whether this needs human escalation"
    )
    estimated_resolution_time: str = Field(
        ..., description="Estimated time to resolve (e.g. '15min', '1day')"
    )
    internal_notes: str | None = Field(
        None, description="Notes for the support agent"
    )
    model_used: str = Field(..., description="Model that produced this analysis")
