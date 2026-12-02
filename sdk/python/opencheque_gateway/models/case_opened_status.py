from enum import StrEnum


class CaseOpenedStatus(StrEnum):
    AWAITING_PROVIDER = "AWAITING_PROVIDER"
    OPEN = "OPEN"

    def __str__(self) -> str:
        return str(self.value)
