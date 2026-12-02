from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define

T = TypeVar("T", bound="ProgramSelection")


@_attrs_define
class ProgramSelection:
    """
    Attributes:
        offering_ids (list[str]):
        optional_offering_ids (list[str]):
        program_ids (list[str]):
    """

    offering_ids: list[str]
    optional_offering_ids: list[str]
    program_ids: list[str]

    def to_dict(self) -> dict[str, Any]:
        offering_ids = self.offering_ids

        optional_offering_ids = self.optional_offering_ids

        program_ids = self.program_ids

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "offering_ids": offering_ids,
                "optional_offering_ids": optional_offering_ids,
                "program_ids": program_ids,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        offering_ids = cast(list[str], d.pop("offering_ids"))

        optional_offering_ids = cast(list[str], d.pop("optional_offering_ids"))

        program_ids = cast(list[str], d.pop("program_ids"))

        program_selection = cls(
            offering_ids=offering_ids,
            optional_offering_ids=optional_offering_ids,
            program_ids=program_ids,
        )

        return program_selection
