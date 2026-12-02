from enum import StrEnum


class AnsweredItemStatus(StrEnum):
    ANSWERED = "ANSWERED"

    def __str__(self) -> str:
        return str(self.value)
