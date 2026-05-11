import pytest
from src.exceptions import InvalidPhoneError
from src.normalizer import normalize


@pytest.mark.parametrize("raw,country_code,expected", [
    # already E.164
    ("+17873204362", "1", "+17873204362"),
    # formatted with separators
    ("+1 (787) 320-4362", "1", "+17873204362"),
    # 10 digits, pad with default country code
    ("7873204362", "1", "+17873204362"),
    # 11 digits, starts with country code
    ("17873204362", "1", "+17873204362"),
    # 00 prefix
    ("0017873204362", "1", "+17873204362"),
    # dashes stripped
    ("787-320-4362", "1", "+17873204362"),
    # spaces stripped
    ("787 320 4362", "1", "+17873204362"),
    # non-default country code
    ("5551234567", "52", "+525551234567"),
    # pre-formatted international E.164 with multi-digit CC
    ("+525551234567", "52", "+525551234567"),
])
def test_normalize_success(raw: str, country_code: str, expected: str) -> None:
    assert normalize(raw, country_code) == expected


@pytest.mark.parametrize("raw,country_code,reason_fragment", [
    # < 8 digits
    ("123", "1", "too few"),
    # 7 digits
    ("1234567", "1", "too few"),
    # 8 digits — ambiguous
    ("12345678", "1", "ambiguous"),
    # 9 digits — ambiguous
    ("123456789", "1", "ambiguous"),
    # 11 digits but wrong country code
    ("27873204362", "1", "does not start with country code"),
    # > 11 digits after stripping
    ("178732043620", "1", "too many"),
])
def test_normalize_invalid(raw: str, country_code: str, reason_fragment: str) -> None:
    with pytest.raises(InvalidPhoneError) as exc_info:
        normalize(raw, country_code)
    assert reason_fragment in exc_info.value.reason
