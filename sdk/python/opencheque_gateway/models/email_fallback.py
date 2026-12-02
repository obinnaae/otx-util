from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="EmailFallback")


@_attrs_define
class EmailFallback:
    """
    Attributes:
        idem (str): Keep this key unchanged for retries of the same operation.
        contact_ref (str):
    """

    idem: str
    contact_ref: str

    def to_dict(self) -> dict[str, Any]:
        idem = self.idem

        contact_ref = self.contact_ref

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "idem": idem,
                "contact_ref": contact_ref,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        idem = d.pop("idem")

        contact_ref = d.pop("contact_ref")

        email_fallback = cls(
            idem=idem,
            contact_ref=contact_ref,
        )

        return email_fallback
