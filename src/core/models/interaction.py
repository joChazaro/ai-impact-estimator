"""
AIInteraction data class for atomic AI usage tracking.

Represents a single AI interaction (request/response pair) during development.
"""

from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator, model_validator


class AIInteraction(BaseModel):
    """
    Atomic unit of AI usage tracking.

    Captures every AI request/response pair with metadata for impact calculation.

    Attributes:
        interaction_id: Unique identifier for this interaction
        session_id: ID of the session this interaction belongs to
        timestamp: When the interaction occurred (UTC)
        type: Type of interaction (completion, chat, inline, refactor)
        model: Model identifier (e.g., "gpt-4-turbo")
        vendor: Vendor/provider (e.g., "openai", "anthropic")
        prompt_tokens: Number of tokens in the request
        completion_tokens: Number of tokens in the response
        total_tokens: Total tokens (automatically calculated)
        file_path: File being edited when interaction occurred
        project_name: Active project/workspace name
        git_branch: Current git branch (optional)
        phase: Detected development phase (optional)
        phase_confidence: Confidence in phase detection (0.0-1.0)
        feature_id: Identifier for spec/feature being worked on (optional)
    """

    interaction_id: UUID = Field(default_factory=uuid4, description="Unique identifier")
    session_id: UUID = Field(description="Parent session ID")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), description="Interaction timestamp"
    )
    type: Literal["completion", "chat", "inline", "refactor"] = Field(
        description="Interaction type"
    )
    model: str = Field(description="Model identifier")
    vendor: str = Field(description="Vendor/provider name")
    prompt_tokens: int = Field(ge=0, description="Prompt token count")
    completion_tokens: int = Field(ge=0, description="Completion token count")
    total_tokens: int = Field(default=0, ge=0, description="Total token count")
    file_path: str = Field(description="File path when interaction occurred")
    project_name: str = Field(description="Project/workspace name")
    git_branch: str | None = Field(default=None, description="Git branch name")
    phase: Literal[
        "specification", "test-writing", "implementation", "debugging", "refactoring", "other"
    ] | None = Field(default=None, description="Development phase")
    phase_confidence: float = Field(
        default=0.0, ge=0.0, le=1.0, description="Phase detection confidence"
    )
    feature_id: str | None = Field(default=None, description="Feature/spec identifier")

    @model_validator(mode="after")
    def calculate_total_tokens(self) -> "AIInteraction":
        """Calculate total_tokens from prompt + completion."""
        self.total_tokens = self.prompt_tokens + self.completion_tokens
        return self

    @field_validator("phase_confidence")
    @classmethod
    def validate_phase_confidence(cls, v: float) -> float:
        """Ensure phase_confidence is in valid range [0.0, 1.0]."""
        if not 0.0 <= v <= 1.0:
            raise ValueError(f"Phase confidence must be between 0.0 and 1.0, got {v}")
        return v

    @field_validator("prompt_tokens", "completion_tokens")
    @classmethod
    def validate_non_negative_tokens(cls, v: int) -> int:
        """Ensure token counts are non-negative."""
        if v < 0:
            raise ValueError(f"Token count must be non-negative, got {v}")
        return v

    def to_dict(self) -> dict:
        """Convert interaction to dictionary."""
        return self.model_dump()

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "session_id": "12345678-1234-5678-1234-567812345678",
                "timestamp": "2026-05-20T10:30:00Z",
                "type": "completion",
                "model": "gpt-4-turbo",
                "vendor": "openai",
                "prompt_tokens": 100,
                "completion_tokens": 50,
                "file_path": "/path/to/file.py",
                "project_name": "my-project",
                "git_branch": "feature/new-feature",
                "phase": "implementation",
                "phase_confidence": 0.85,
            }
        }
