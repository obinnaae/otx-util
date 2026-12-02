from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.answered_item import AnsweredItem
    from ..models.unavailable_item import UnavailableItem


T = TypeVar("T", bound="Verification")


@_attrs_define
class Verification:
    """
    Attributes:
        case_id (str):
        publisher_id (str):
        items (list[AnsweredItem | UnavailableItem]):
        charged_minor (int):
        unavailable_items (list[str] | Unset):
    """

    case_id: str
    publisher_id: str
    items: list[AnsweredItem | UnavailableItem]
    charged_minor: int
    unavailable_items: list[str] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.answered_item import AnsweredItem

        case_id = self.case_id

        publisher_id = self.publisher_id

        items = []
        for items_item_data in self.items:
            items_item: dict[str, Any]
            if isinstance(items_item_data, AnsweredItem):
                items_item = items_item_data.to_dict()
            else:
                items_item = items_item_data.to_dict()

            items.append(items_item)

        charged_minor = self.charged_minor

        unavailable_items: list[str] | Unset = UNSET
        if not isinstance(self.unavailable_items, Unset):
            unavailable_items = self.unavailable_items

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "case_id": case_id,
                "publisher_id": publisher_id,
                "items": items,
                "charged_minor": charged_minor,
            }
        )
        if unavailable_items is not UNSET:
            field_dict["unavailable_items"] = unavailable_items

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.answered_item import AnsweredItem
        from ..models.unavailable_item import UnavailableItem

        d = dict(src_dict)
        case_id = d.pop("case_id")

        publisher_id = d.pop("publisher_id")

        items = []
        _items = d.pop("items")
        for items_item_data in _items:

            def _parse_items_item(data: object) -> AnsweredItem | UnavailableItem:
                try:
                    if not isinstance(data, dict):
                        raise TypeError()
                    componentsschemas_verification_item_type_0 = AnsweredItem.from_dict(
                        data
                    )

                    return componentsschemas_verification_item_type_0
                except (TypeError, ValueError, AttributeError, KeyError):
                    pass
                if not isinstance(data, dict):
                    raise TypeError()
                componentsschemas_verification_item_type_1 = UnavailableItem.from_dict(
                    data
                )

                return componentsschemas_verification_item_type_1

            items_item = _parse_items_item(items_item_data)

            items.append(items_item)

        charged_minor = d.pop("charged_minor")

        unavailable_items = cast(list[str], d.pop("unavailable_items", UNSET))

        verification = cls(
            case_id=case_id,
            publisher_id=publisher_id,
            items=items,
            charged_minor=charged_minor,
            unavailable_items=unavailable_items,
        )

        verification.additional_properties = d
        return verification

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
