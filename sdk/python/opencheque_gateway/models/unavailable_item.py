from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.unavailable_item_status import UnavailableItemStatus

T = TypeVar("T", bound="UnavailableItem")


@_attrs_define
class UnavailableItem:
    """
    Attributes:
        offering_id (str):
        status (UnavailableItemStatus):
        error (str):
    """

    offering_id: str
    status: UnavailableItemStatus
    error: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        offering_id = self.offering_id

        status = self.status.value

        error = self.error

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "offering_id": offering_id,
                "status": status,
                "error": error,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        offering_id = d.pop("offering_id")

        status = UnavailableItemStatus(d.pop("status"))

        error = d.pop("error")

        unavailable_item = cls(
            offering_id=offering_id,
            status=status,
            error=error,
        )

        unavailable_item.additional_properties = d
        return unavailable_item

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
