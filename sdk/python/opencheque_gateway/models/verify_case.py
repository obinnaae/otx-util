from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="VerifyCase")


@_attrs_define
class VerifyCase:
    """
    Attributes:
        idem (str): Keep this key unchanged for retries of the same operation.
    """

    idem: str

    def to_dict(self) -> dict[str, Any]:
        idem = self.idem

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "idem": idem,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        idem = d.pop("idem")

        verify_case = cls(
            idem=idem,
        )

        return verify_case
