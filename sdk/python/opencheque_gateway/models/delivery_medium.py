from enum import StrEnum


class DeliveryMedium(StrEnum):
    EMAIL = "EMAIL"
    PHONE = "PHONE"

    def __str__(self) -> str:
        return str(self.value)
