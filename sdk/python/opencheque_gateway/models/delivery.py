from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.delivery_medium import DeliveryMedium
from ..types import UNSET, Unset

T = TypeVar("T", bound="Delivery")


@_attrs_define
class Delivery:
    """
    Attributes:
        medium (DeliveryMedium):
        sends_remaining (int):
        email_fallback_at (int | Unset):
        resend_at (int | Unset):
    """

    medium: DeliveryMedium
    sends_remaining: int
    email_fallback_at: int | Unset = UNSET
    resend_at: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        medium = self.medium.value

        sends_remaining = self.sends_remaining

        email_fallback_at = self.email_fallback_at

        resend_at = self.resend_at

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "medium": medium,
                "sends_remaining": sends_remaining,
            }
        )
        if email_fallback_at is not UNSET:
            field_dict["email_fallback_at"] = email_fallback_at
        if resend_at is not UNSET:
            field_dict["resend_at"] = resend_at

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        medium = DeliveryMedium(d.pop("medium"))

        sends_remaining = d.pop("sends_remaining")

        email_fallback_at = d.pop("email_fallback_at", UNSET)

        resend_at = d.pop("resend_at", UNSET)

        delivery = cls(
            medium=medium,
            sends_remaining=sends_remaining,
            email_fallback_at=email_fallback_at,
            resend_at=resend_at,
        )

        delivery.additional_properties = d
        return delivery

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
