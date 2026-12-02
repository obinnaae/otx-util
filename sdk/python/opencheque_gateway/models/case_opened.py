from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.case_opened_status import CaseOpenedStatus
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.program_selection import ProgramSelection


T = TypeVar("T", bound="CaseOpened")


@_attrs_define
class CaseOpened:
    """
    Attributes:
        case_id (str):
        case_handle (str):
        status (CaseOpenedStatus):
        expires_at (int):
        selection (ProgramSelection | Unset):
    """

    case_id: str
    case_handle: str
    status: CaseOpenedStatus
    expires_at: int
    selection: ProgramSelection | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        case_id = self.case_id

        case_handle = self.case_handle

        status = self.status.value

        expires_at = self.expires_at

        selection: dict[str, Any] | Unset = UNSET
        if not isinstance(self.selection, Unset):
            selection = self.selection.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "case_id": case_id,
                "case_handle": case_handle,
                "status": status,
                "expires_at": expires_at,
            }
        )
        if selection is not UNSET:
            field_dict["selection"] = selection

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.program_selection import ProgramSelection

        d = dict(src_dict)
        case_id = d.pop("case_id")

        case_handle = d.pop("case_handle")

        status = CaseOpenedStatus(d.pop("status"))

        expires_at = d.pop("expires_at")

        _selection = d.pop("selection", UNSET)
        selection: ProgramSelection | Unset
        if isinstance(_selection, Unset):
            selection = UNSET
        else:
            selection = ProgramSelection.from_dict(_selection)

        case_opened = cls(
            case_id=case_id,
            case_handle=case_handle,
            status=status,
            expires_at=expires_at,
            selection=selection,
        )

        case_opened.additional_properties = d
        return case_opened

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
