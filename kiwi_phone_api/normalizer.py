"""Pure E.164 phone number normalization logic for NANP numbers."""

# --------------------------------------------------------------------------------------
# Libraries
# --------------------------------------------------------------------------------------
import re

from kiwi_phone_api.exceptions import PhoneNormalizationError

# --------------------------------------------------------------------------------------
# Global Variables
# - Note1: Pre-compiled pattern strips every non-digit character from the input.
# --------------------------------------------------------------------------------------
_NON_DIGITS: re.Pattern[str] = re.compile(r"\D")

# --------------------------------------------------------------------------------------
# Functions
# --------------------------------------------------------------------------------------


def normalize(raw: str, default_country_code: str = "1") -> str:
    """Normalize a raw phone string to E.164 format for NANP numbers.

    Strips non-digit characters and applies a rule-based pipeline for
    North American Numbering Plan (NANP) numbers with country code +1.
    Rules are evaluated in priority order; the first match wins.

    Normalization rules applied in order:
        1. Empty or whitespace-only input → raises PhoneNormalizationError.
        2. After stripping non-digits, fewer than 8 digits remain → raises.
        3. Raw string starts with '+' → return '+' + all digits (handles
           formatted E.164 such as "+1 (787) 320-4362").
        4. Digit string starts with '00' → international prefix, replace
           with '+' (e.g. "0017873204362" → "+17873204362").
        5. Exactly 10 digits → local NANP, prepend '+{default_country_code}'
           (e.g. "7873204362" → "+17873204362").
        6. Exactly 11 digits beginning with '1' → full NANP with country
           code, prepend '+' (e.g. "17873204362" → "+17873204362").
        7. Any other shape → raises PhoneNormalizationError.

    Args:
        raw: The raw phone string to normalize. May contain formatting
            characters such as spaces, dashes, parentheses, and dots.
        default_country_code: NANP country code to prepend when only 10
            digits are present. Defaults to "1" (United States / Puerto Rico).

    Returns:
        The normalized phone number in E.164 format, e.g. "+17873204362".

    Raises:
        PhoneNormalizationError: If the input is empty, too short after
            stripping non-digits, or cannot be mapped to a valid NANP number.
    """
    if not raw or not raw.strip():
        raise PhoneNormalizationError("Phone number cannot be empty.")

    digits = _NON_DIGITS.sub("", raw)

    if len(digits) < 8:
        raise PhoneNormalizationError(
            f"Phone number too short after stripping non-digit characters: '{raw}'."
        )

    # Numbers with an explicit '+' prefix are treated as already in E.164 form.
    # Re-stripping and re-prefixing handles formatted variants like "+1 (787) 320-4362".
    if raw.strip().startswith("+"):
        return "+" + digits

    # International dialing prefix '00' maps directly to the '+' E.164 prefix.
    if digits.startswith("00"):
        return "+" + digits[2:]

    # 10-digit NANP local number — prepend the country code.
    if len(digits) == 10:
        return "+" + default_country_code + digits

    # 11-digit NANP number that already carries the country code digit '1'.
    if len(digits) == 11 and digits.startswith("1"):
        return "+" + digits

    raise PhoneNormalizationError(
        f"Unable to normalize phone number to E.164: '{raw}'."
    )
