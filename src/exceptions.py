class PhoneNormalizationError(Exception):
    """Base class for all phone normalization errors."""


class InvalidPhoneError(PhoneNormalizationError):
    def __init__(self, raw: str, reason: str) -> None:
        self.raw = raw
        self.reason = reason
        super().__init__(f"Invalid phone '{raw}': {reason}")
