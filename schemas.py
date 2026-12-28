"""Typed data contract for model-generated tasks."""
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TaskItem(BaseModel):
    """A task object that application code can safely consume."""

    model_config = ConfigDict(extra="forbid", strict=True)

    title: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=500)
    priority: Literal["low", "medium", "high"]
    due_date: str | None
    tags: list[str] = Field(max_length=8)
    estimated_minutes: int = Field(ge=1, le=1440)

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, value: str | None) -> str | None:
        if value is not None:
            try:
                date.fromisoformat(value)
            except ValueError as exc:
                raise ValueError("due_date must use YYYY-MM-DD format") from exc
        return value

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str]) -> list[str]:
        if any(not tag.strip() or len(tag) > 30 for tag in value):
            raise ValueError("each tag must contain 1-30 non-whitespace characters")
        return value
