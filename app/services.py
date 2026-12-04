"""Business rules of TaskTracker: pure functions, no Flask, no I/O."""

MAX_TITLE_LENGTH = 120


class ValidationError(ValueError):
    """Raised when a payload violates a business rule."""


def validate_title(raw: object) -> str:
    """Return the cleaned title or raise ValidationError."""
    if raw is None:
        raise ValidationError("title is required")
    if not isinstance(raw, str):
        raise ValidationError("title must be a string")
    title = raw.strip()
    if not title:
        raise ValidationError("title must not be blank")
    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError(f"title longer than {MAX_TITLE_LENGTH} chars")
    return title
