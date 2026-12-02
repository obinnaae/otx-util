from enum import StrEnum


class ErrorResponseBilling(StrEnum):
    NOT_CAPTURED = "NOT_CAPTURED"
    UNKNOWN = "UNKNOWN"

    def __str__(self) -> str:
        return str(self.value)
