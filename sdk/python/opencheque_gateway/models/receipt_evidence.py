from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.release_inclusion import ReleaseInclusion


T = TypeVar("T", bound="ReceiptEvidence")


@_attrs_define
class ReceiptEvidence:
    """
    Attributes:
        receipt (str):
        registration (str):
        inclusion (ReleaseInclusion):
    """

    receipt: str
    registration: str
    inclusion: ReleaseInclusion

    def to_dict(self) -> dict[str, Any]:
        receipt = self.receipt

        registration = self.registration

        inclusion = self.inclusion.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "receipt": receipt,
                "registration": registration,
                "inclusion": inclusion,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.release_inclusion import ReleaseInclusion

        d = dict(src_dict)
        receipt = d.pop("receipt")

        registration = d.pop("registration")

        inclusion = ReleaseInclusion.from_dict(d.pop("inclusion"))

        receipt_evidence = cls(
            receipt=receipt,
            registration=registration,
            inclusion=inclusion,
        )

        return receipt_evidence
