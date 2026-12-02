from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="VerifyReference")


@_attrs_define
class VerifyReference:
    """
    Attributes:
        case_id (str):
        idem (str): Keep this key unchanged for retries of the same operation.
    """

    case_id: str
    idem: str

    def to_dict(self) -> dict[str, Any]:
        case_id = self.case_id

        idem = self.idem

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "case_id": case_id,
                "idem": idem,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        case_id = d.pop("case_id")

        idem = d.pop("idem")

        verify_reference = cls(
            case_id=case_id,
            idem=idem,
        )

        return verify_reference
