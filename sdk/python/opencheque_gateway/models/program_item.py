from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="ProgramItem")


@_attrs_define
class ProgramItem:
    """
    Attributes:
        id (str):
        claim (str):
        version (str):
        required (bool):
    """

    id: str
    claim: str
    version: str
    required: bool

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        claim = self.claim

        version = self.version

        required = self.required

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "id": id,
                "claim": claim,
                "version": version,
                "required": required,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        id = d.pop("id")

        claim = d.pop("claim")

        version = d.pop("version")

        required = d.pop("required")

        program_item = cls(
            id=id,
            claim=claim,
            version=version,
            required=required,
        )

        return program_item
