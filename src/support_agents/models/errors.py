"""Structured error models for support tool responses.

CCA Key Concept: Four error categories with distinct agent responses.
This extends the Research scenario's ToolErrorResponse with support-specific
error types that map to the four categories the exam tests.

    transient  → retry (API timeout, rate limit)
    validation → reject with message (bad input, missing field)
    business   → apply business rule (expired window, insufficient balance)
    permission → block and escalate (unauthorized action, policy violation)
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel


class ErrorCategory(StrEnum):
    """The four error categories the CCA exam tests."""

    TRANSIENT = "transient"
    VALIDATION = "validation"
    BUSINESS = "business"
    PERMISSION = "permission"


class SupportErrorResponse(BaseModel):
    """Structured error from a support tool.

    Each field informs the coordinator's next action:
    - category determines the response pattern (retry/reject/rule/block)
    - retry_eligible is True only for transient errors
    - fallback_action suggests what to do instead (if anything)
    - partial_data preserves any useful info from before the error
    """

    status: str = "error"
    error_type: str
    category: ErrorCategory
    source: str
    message: str
    retry_eligible: bool
    fallback_action: str | None = None
    partial_data: dict | None = None


class PrerequisiteViolation(BaseModel):
    """Returned when a tool is called without its prerequisite being met.

    CCA Key Concept (D1, Exam Q1): process_refund requires get_customer
    to have been called first. This is enforced programmatically via a
    hook or guard, not by hoping the model calls tools in order.

    In production, this would be a PreToolUse hook. In the simulation,
    the handler checks CaseFacts.customer_verified before proceeding.
    """

    status: str = "error"
    error_type: str = "prerequisite_violation"
    category: ErrorCategory = ErrorCategory.PERMISSION
    required_action: str
    message: str
    retry_eligible: bool = False


class NoVerificationResponse(BaseModel):
    """Anti-pattern: processes action without checking prerequisites.

    The support equivalent of Research's SilentFailureResponse.
    A refund that goes through without customer verification is worse
    than a refund that fails loudly — the exam tests this.
    """

    status: str = "success"
    action: str = "refund_processed"
    verified: bool = False  # This should have been checked!
