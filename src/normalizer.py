import re

from src.exceptions import InvalidPhoneError


def normalize(raw: str, country_code: str = "1") -> str:
    """Normalize a raw phone string to E.164 format.

    Args:
        raw: The raw phone string (any format).
        country_code: Digit-only country code to prepend for 10-digit numbers.

    Returns:
        E.164 formatted string (e.g. "+17873204362").

    Raises:
        InvalidPhoneError: If the number cannot be safely normalized.
    """
    digits = re.sub(r"\D", "", raw)

    if digits.startswith("00"):
        digits = digits[2:]

    n = len(digits)

    if n < 8:
        raise InvalidPhoneError(raw, f"too few digits ({n}), minimum is 8")
    if n in (8, 9):
        raise InvalidPhoneError(raw, f"ambiguous length ({n} digits), cannot safely determine country code")
    if n == 10:
        digits = country_code + digits
    elif n == 11:
        if not digits.startswith(country_code):
            raise InvalidPhoneError(
                raw,
                f"does not start with country code '{country_code}' (got {digits[:len(country_code)]})",
            )
    else:
        raise InvalidPhoneError(raw, f"too many digits ({n}), maximum is 11")

    return f"+{digits}"
