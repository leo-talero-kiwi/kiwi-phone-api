import pytest
from src.exceptions import InvalidPhoneError, PhoneNormalizationError


def test_invalid_phone_error_is_normalization_error():
    err = InvalidPhoneError(raw="123", reason="too few digits")
    assert isinstance(err, PhoneNormalizationError)


def test_invalid_phone_error_stores_raw_and_reason():
    err = InvalidPhoneError(raw="abc", reason="no digits")
    assert err.raw == "abc"
    assert err.reason == "no digits"


def test_invalid_phone_error_message():
    err = InvalidPhoneError(raw="123", reason="too few digits")
    assert str(err) == "Invalid phone '123': too few digits"
