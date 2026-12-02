from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define

T = TypeVar("T", bound="ProviderChoice")


@_attrs_define
class ProviderChoice:
    """
    Attributes:
        country (str):
        brand_id (None | str):
    """

    country: str
    brand_id: None | str

    def to_dict(self) -> dict[str, Any]:
        country = self.country

        brand_id: None | str
        brand_id = self.brand_id

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "country": country,
                "brand_id": brand_id,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        country = d.pop("country")

        def _parse_brand_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        brand_id = _parse_brand_id(d.pop("brand_id"))

        provider_choice = cls(
            country=country,
            brand_id=brand_id,
        )

        return provider_choice
