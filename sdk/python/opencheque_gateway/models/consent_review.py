from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.consent_review_contact_kind import ConsentReviewContactKind
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.delivery import Delivery


T = TypeVar("T", bound="ConsentReview")


@_attrs_define
class ConsentReview:
    """
    Attributes:
        case_id (str):
        status (str):
        publisher_id (str):
        purpose (str):
        locale (None | str):
        notice (None | str):
        contact_kind (ConsentReviewContactKind):
        contact_hint (str):
        selected (list[str]):
        optional (list[str]):
        delivery (Delivery | None):
        lawful_basis (None | str | Unset):
    """

    case_id: str
    status: str
    publisher_id: str
    purpose: str
    locale: None | str
    notice: None | str
    contact_kind: ConsentReviewContactKind
    contact_hint: str
    selected: list[str]
    optional: list[str]
    delivery: Delivery | None
    lawful_basis: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.delivery import Delivery

        case_id = self.case_id

        status = self.status

        publisher_id = self.publisher_id

        purpose = self.purpose

        locale: None | str
        locale = self.locale

        notice: None | str
        notice = self.notice

        contact_kind = self.contact_kind.value

        contact_hint = self.contact_hint

        selected = self.selected

        optional = self.optional

        delivery: dict[str, Any] | None
        if isinstance(self.delivery, Delivery):
            delivery = self.delivery.to_dict()
        else:
            delivery = self.delivery

        lawful_basis: None | str | Unset
        if isinstance(self.lawful_basis, Unset):
            lawful_basis = UNSET
        else:
            lawful_basis = self.lawful_basis

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "case_id": case_id,
                "status": status,
                "publisher_id": publisher_id,
                "purpose": purpose,
                "locale": locale,
                "notice": notice,
                "contact_kind": contact_kind,
                "contact_hint": contact_hint,
                "selected": selected,
                "optional": optional,
                "delivery": delivery,
            }
        )
        if lawful_basis is not UNSET:
            field_dict["lawful_basis"] = lawful_basis

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.delivery import Delivery

        d = dict(src_dict)
        case_id = d.pop("case_id")

        status = d.pop("status")

        publisher_id = d.pop("publisher_id")

        purpose = d.pop("purpose")

        def _parse_locale(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        locale = _parse_locale(d.pop("locale"))

        def _parse_notice(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        notice = _parse_notice(d.pop("notice"))

        contact_kind = ConsentReviewContactKind(d.pop("contact_kind"))

        contact_hint = d.pop("contact_hint")

        selected = cast(list[str], d.pop("selected"))

        optional = cast(list[str], d.pop("optional"))

        def _parse_delivery(data: object) -> Delivery | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                delivery_type_0 = Delivery.from_dict(data)

                return delivery_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(Delivery | None, data)

        delivery = _parse_delivery(d.pop("delivery"))

        def _parse_lawful_basis(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        lawful_basis = _parse_lawful_basis(d.pop("lawful_basis", UNSET))

        consent_review = cls(
            case_id=case_id,
            status=status,
            publisher_id=publisher_id,
            purpose=purpose,
            locale=locale,
            notice=notice,
            contact_kind=contact_kind,
            contact_hint=contact_hint,
            selected=selected,
            optional=optional,
            delivery=delivery,
            lawful_basis=lawful_basis,
        )

        consent_review.additional_properties = d
        return consent_review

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
