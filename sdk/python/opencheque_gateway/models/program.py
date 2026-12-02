from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.program_item import ProgramItem


T = TypeVar("T", bound="Program")


@_attrs_define
class Program:
    """
    Attributes:
        id (str):
        name (str):
        purpose (str):
        items (list[ProgramItem]):
    """

    id: str
    name: str
    purpose: str
    items: list[ProgramItem]

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        name = self.name

        purpose = self.purpose

        items = []
        for items_item_data in self.items:
            items_item = items_item_data.to_dict()
            items.append(items_item)

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "id": id,
                "name": name,
                "purpose": purpose,
                "items": items,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.program_item import ProgramItem

        d = dict(src_dict)
        id = d.pop("id")

        name = d.pop("name")

        purpose = d.pop("purpose")

        items = []
        _items = d.pop("items")
        for items_item_data in _items:
            items_item = ProgramItem.from_dict(items_item_data)

            items.append(items_item)

        program = cls(
            id=id,
            name=name,
            purpose=purpose,
            items=items,
        )

        return program
