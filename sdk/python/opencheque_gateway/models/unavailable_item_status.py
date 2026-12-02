from enum import StrEnum


class UnavailableItemStatus(StrEnum):
    UNAVAILABLE = "UNAVAILABLE"

    def __str__(self) -> str:
        return str(self.value)
