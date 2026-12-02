from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="Offering")


@_attrs_define
class Offering:
    """
    Attributes:
        id (str):
        publisher_id (str):
        claim (str):
        price_minor (int):
        currency (str):
        consent_required (bool):
        consent_level (str):
        media (list[str]):
        purposes (list[str]):
        eligible (bool):
        eligible_purposes (list[str]):
        availability (str):
    """

    id: str
    publisher_id: str
    claim: str
    price_minor: int
    currency: str
    consent_required: bool
    consent_level: str
    media: list[str]
    purposes: list[str]
    eligible: bool
    eligible_purposes: list[str]
    availability: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        publisher_id = self.publisher_id

        claim = self.claim

        price_minor = self.price_minor

        currency = self.currency

        consent_required = self.consent_required

        consent_level = self.consent_level

        media = self.media

        purposes = self.purposes

        eligible = self.eligible

        eligible_purposes = self.eligible_purposes

        availability = self.availability

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "publisher_id": publisher_id,
                "claim": claim,
                "price_minor": price_minor,
                "currency": currency,
                "consent_required": consent_required,
                "consent_level": consent_level,
                "media": media,
                "purposes": purposes,
                "eligible": eligible,
                "eligible_purposes": eligible_purposes,
                "availability": availability,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        id = d.pop("id")

        publisher_id = d.pop("publisher_id")

        claim = d.pop("claim")

        price_minor = d.pop("price_minor")

        currency = d.pop("currency")

        consent_required = d.pop("consent_required")

        consent_level = d.pop("consent_level")

        media = cast(list[str], d.pop("media"))

        purposes = cast(list[str], d.pop("purposes"))

        eligible = d.pop("eligible")

        eligible_purposes = cast(list[str], d.pop("eligible_purposes"))

        availability = d.pop("availability")

        offering = cls(
            id=id,
            publisher_id=publisher_id,
            claim=claim,
            price_minor=price_minor,
            currency=currency,
            consent_required=consent_required,
            consent_level=consent_level,
            media=media,
            purposes=purposes,
            eligible=eligible,
            eligible_purposes=eligible_purposes,
            availability=availability,
        )

        offering.additional_properties = d
        return offering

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
