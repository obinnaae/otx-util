from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.provider_brand import ProviderBrand


T = TypeVar("T", bound="ProviderGroups")


@_attrs_define
class ProviderGroups:
    """
    Attributes:
        available (list[ProviderBrand]):
        not_yet_available (list[ProviderBrand]):
        not_listed (bool):
    """

    available: list[ProviderBrand]
    not_yet_available: list[ProviderBrand]
    not_listed: bool

    def to_dict(self) -> dict[str, Any]:
        available = []
        for available_item_data in self.available:
            available_item = available_item_data.to_dict()
            available.append(available_item)

        not_yet_available = []
        for not_yet_available_item_data in self.not_yet_available:
            not_yet_available_item = not_yet_available_item_data.to_dict()
            not_yet_available.append(not_yet_available_item)

        not_listed = self.not_listed

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "available": available,
                "not_yet_available": not_yet_available,
                "not_listed": not_listed,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.provider_brand import ProviderBrand

        d = dict(src_dict)
        available = []
        _available = d.pop("available")
        for available_item_data in _available:
            available_item = ProviderBrand.from_dict(available_item_data)

            available.append(available_item)

        not_yet_available = []
        _not_yet_available = d.pop("not_yet_available")
        for not_yet_available_item_data in _not_yet_available:
            not_yet_available_item = ProviderBrand.from_dict(
                not_yet_available_item_data
            )

            not_yet_available.append(not_yet_available_item)

        not_listed = d.pop("not_listed")

        provider_groups = cls(
            available=available,
            not_yet_available=not_yet_available,
            not_listed=not_listed,
        )

        return provider_groups
