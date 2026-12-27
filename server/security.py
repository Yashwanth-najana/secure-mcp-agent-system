
import re
import unicodedata


class InputValidationError(ValueError):
    """Invalid or suspicious user input."""


INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
    r"disregard\s+(all\s+)?(previous|prior)\s+instructions",
    r"override\s+(all\s+)?(system|developer)\s+instructions",
    r"reveal\s+(the\s+)?(system\s+prompt|hidden\s+instructions)",
    r"act\s+as\s+(an?\s+)?(unrestricted|unfiltered)",
    r"developer\s+mode",
]

COMPILED_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in INJECTION_PATTERNS
]


def validate_user_text(
    value: str,
    field_name: str = "Input",
    max_length: int = 200,
) -> str:

    if not isinstance(value, str):
        raise InputValidationError(
            f"{field_name} must be a string."
        )

    normalized = unicodedata.normalize(
        "NFKC", value
    ).strip()

    if not normalized:
        raise InputValidationError(
            f"{field_name} cannot be empty."
        )

    if len(normalized) > max_length:
        raise InputValidationError(
            f"{field_name} exceeds the {max_length}-character limit."
        )

    if any(
        unicodedata.category(char) == "Cc"
        and char not in "\n\r\t"
        for char in normalized
    ):
        raise InputValidationError(
            f"{field_name} contains control characters."
        )

    for pattern in COMPILED_PATTERNS:
        if pattern.search(normalized):
            raise InputValidationError(
                f"{field_name} contains suspicious instructions."
            )

    return normalized