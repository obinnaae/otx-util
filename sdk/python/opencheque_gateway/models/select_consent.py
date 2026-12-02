from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="SelectConsent")


@_attrs_define
class SelectConsent:
    """
    Attributes:
        deselected (list[str] | Unset):
    """

    deselected: list[str] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        deselected: list[str] | Unset = UNSET
        if not isinstance(self.deselected, Unset):
            deselected = self.deselected

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if deselected is not UNSET:
            field_dict["deselected"] = deselected

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        deselected = cast(list[str], d.pop("deselected", UNSET))

        select_consent = cls(
            deselected=deselected,
        )

        return select_consent
