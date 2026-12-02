from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.answered_item_status import AnsweredItemStatus

if TYPE_CHECKING:
    from ..models.answered_item_outputs import AnsweredItemOutputs


T = TypeVar("T", bound="AnsweredItem")


@_attrs_define
class AnsweredItem:
    """
    Attributes:
        offering_id (str):
        status (AnsweredItemStatus):
        outputs (AnsweredItemOutputs):
        receipt_id (str):
        receipt (str):
    """

    offering_id: str
    status: AnsweredItemStatus
    outputs: AnsweredItemOutputs
    receipt_id: str
    receipt: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        offering_id = self.offering_id

        status = self.status.value

        outputs = self.outputs.to_dict()

        receipt_id = self.receipt_id

        receipt = self.receipt

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "offering_id": offering_id,
                "status": status,
                "outputs": outputs,
                "receipt_id": receipt_id,
                "receipt": receipt,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.answered_item_outputs import AnsweredItemOutputs

        d = dict(src_dict)
        offering_id = d.pop("offering_id")

        status = AnsweredItemStatus(d.pop("status"))

        outputs = AnsweredItemOutputs.from_dict(d.pop("outputs"))

        receipt_id = d.pop("receipt_id")

        receipt = d.pop("receipt")

        answered_item = cls(
            offering_id=offering_id,
            status=status,
            outputs=outputs,
            receipt_id=receipt_id,
            receipt=receipt,
        )

        answered_item.additional_properties = d
        return answered_item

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
