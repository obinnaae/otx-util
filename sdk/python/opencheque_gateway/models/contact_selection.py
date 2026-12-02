from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="ContactSelection")


@_attrs_define
class ContactSelection:
    """
    Attributes:
        contact_ref (str):
    """

    contact_ref: str

    def to_dict(self) -> dict[str, Any]:
        contact_ref = self.contact_ref

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "contact_ref": contact_ref,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        contact_ref = d.pop("contact_ref")

        contact_selection = cls(
            contact_ref=contact_ref,
        )

        return contact_selection
