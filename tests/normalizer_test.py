"""Unit tests for the pure phone number normalization logic."""

# --------------------------------------------------------------------------------------
# Libraries
# --------------------------------------------------------------------------------------
import pytest

from kiwi_phone_api.exceptions import PhoneNormalizationError
from kiwi_phone_api.normalizer import normalize

# --------------------------------------------------------------------------------------
# Functions
# - Note1: Each test exercises exactly one normalization rule or error branch
# -        to maintain clear branch coverage mapping.
# --------------------------------------------------------------------------------------


def test_normalize_already_e164_passes_through() -> None:
    """E.164 numbers with '+' prefix are returned unchanged in digit content."""
    assert normalize("+17873204362") == "+17873204362"


def test_normalize_formatted_e164_strips_separators() -> None:
    """E.164 numbers with formatting characters are stripped and re-prefixed."""
    assert normalize("+1 (787) 320-4362") == "+17873204362"


def test_normalize_ten_digits_prepends_country_code() -> None:
    """A 10-digit local NANP number receives the default country code prefix."""
    assert normalize("7873204362") == "+17873204362"


def test_normalize_ten_digits_custom_country_code() -> None:
    """The default_country_code parameter is used when 10 digits are given."""
    assert normalize("7873204362", default_country_code="52") == "+527873204362"


def test_normalize_eleven_digits_starting_with_one() -> None:
    """An 11-digit NANP number already carrying country code '1' gets '+' prefix."""
    assert normalize("17873204362") == "+17873204362"


def test_normalize_double_zero_prefix_replaces_with_plus() -> None:
    """International '00' prefix is replaced with the E.164 '+' character."""
    assert normalize("0017873204362") == "+17873204362"


def test_normalize_empty_string_raises() -> None:
    """Empty string input raises PhoneNormalizationError."""
    with pytest.raises(PhoneNormalizationError, match="cannot be empty"):
        normalize("")


def test_normalize_whitespace_only_raises() -> None:
    """Whitespace-only string raises PhoneNormalizationError."""
    with pytest.raises(PhoneNormalizationError, match="cannot be empty"):
        normalize("   ")


def test_normalize_too_short_after_stripping_raises() -> None:
    """Input with fewer than 8 digits after stripping raises PhoneNormalizationError."""
    with pytest.raises(PhoneNormalizationError, match="too short"):
        normalize("123")


def test_normalize_letters_stripped_leaving_too_few_digits_raises() -> None:
    """Alphabetic characters are stripped; if remaining digits < 8, raises."""
    with pytest.raises(PhoneNormalizationError, match="too short"):
        normalize("+1-800-HI")


def test_normalize_unicode_whitespace_is_treated_as_non_digit() -> None:
    """Non-breaking space is stripped as a non-digit character."""
    # '\u00a0' is a non-breaking space — not matched by r'\D', so it stays
    # in the digit-stripped result only if it's a digit character. It is not,
    # so it is stripped and the result is a clean 10-digit NANP number.
    assert normalize("\u00a07873204362") == "+17873204362"


def test_normalize_unresolvable_number_raises() -> None:
    """A 9-digit number that matches no rule raises PhoneNormalizationError."""
    with pytest.raises(PhoneNormalizationError, match="Unable to normalize"):
        normalize("123456789")


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("+17873204362", "+17873204362"),
        ("+1 (787) 320-4362", "+17873204362"),
        ("7873204362", "+17873204362"),
        ("17873204362", "+17873204362"),
        ("0017873204362", "+17873204362"),
    ],
)
def test_normalize_parametrized_happy_paths(raw: str, expected: str) -> None:
    """All five spec-defined normalization cases produce the correct E.164 output."""
    assert normalize(raw) == expected
