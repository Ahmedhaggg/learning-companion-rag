"""Shared base schemas used across the API."""

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """Standard error response schema."""

    detail: str
    error_code: str | None = None


class HealthCheckResponse(BaseModel):
    """Health check endpoint response schema."""

    status: str
    version: str
