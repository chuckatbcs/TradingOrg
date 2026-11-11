"""Structured error hierarchy for the trading firm."""

from __future__ import annotations


class FirmError(Exception):
    """Base exception for all firm-related errors."""

    def __init__(self, message: str, code: str | None = None):
        self.message = message
        self.code = code or self.__class__.__name__
        super().__init__(self.message)

    def to_dict(self) -> dict[str, str]:
        return {"error": self.code, "message": self.message}


class FirmConfigError(FirmError):
    """Configuration validation failures."""


class FirmDBError(FirmError):
    """Database operation failures."""


class FirmExecutionError(FirmError):
    """Trade execution failures."""


class FirmRiskError(FirmError):
    """Risk limit violations."""


class FirmSignalError(FirmError):
    """Signal fusion or gating failures."""


class FirmNetworkError(FirmError):
    """External API connectivity failures."""

    def __init__(self, message: str, original_error: Exception | None = None):
        super().__init__(message)
        self.original_error = original_error


class FirmRateLimitError(FirmNetworkError):
    """API rate limit exceeded."""


class FirmAuthError(FirmNetworkError):
    """Authentication/authorization failure."""


class FirmValidationError(FirmError):
    """Input validation failures."""
