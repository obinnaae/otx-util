from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.release_entry import ReleaseEntry


T = TypeVar("T", bound="ReleaseInclusion")


@_attrs_define
class ReleaseInclusion:
    """
    Attributes:
        entry (ReleaseEntry):
        checkpoint (str):
    """

    entry: ReleaseEntry
    checkpoint: str

    def to_dict(self) -> dict[str, Any]:
        entry = self.entry.to_dict()

        checkpoint = self.checkpoint

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "entry": entry,
                "checkpoint": checkpoint,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.release_entry import ReleaseEntry

        d = dict(src_dict)
        entry = ReleaseEntry.from_dict(d.pop("entry"))

        checkpoint = d.pop("checkpoint")

        release_inclusion = cls(
            entry=entry,
            checkpoint=checkpoint,
        )

        return release_inclusion
