from enum import StrEnum


class ConsentReviewContactKind(StrEnum):
    EMAIL = "EMAIL"
    PHONE = "PHONE"

    def __str__(self) -> str:
        return str(self.value)
