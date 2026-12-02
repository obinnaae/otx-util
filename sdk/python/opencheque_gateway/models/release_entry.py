from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="ReleaseEntry")


@_attrs_define
class ReleaseEntry:
    """
    Attributes:
        sequence (int):
        previous_hash (str):
        registration_digest (str):
        release_manifest_digest (str):
        publisher_id (str):
        node_id (str):
        recorded_at (int):
    """

    sequence: int
    previous_hash: str
    registration_digest: str
    release_manifest_digest: str
    publisher_id: str
    node_id: str
    recorded_at: int

    def to_dict(self) -> dict[str, Any]:
        sequence = self.sequence

        previous_hash = self.previous_hash

        registration_digest = self.registration_digest

        release_manifest_digest = self.release_manifest_digest

        publisher_id = self.publisher_id

        node_id = self.node_id

        recorded_at = self.recorded_at

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "sequence": sequence,
                "previous_hash": previous_hash,
                "registration_digest": registration_digest,
                "release_manifest_digest": release_manifest_digest,
                "publisher_id": publisher_id,
                "node_id": node_id,
                "recorded_at": recorded_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        sequence = d.pop("sequence")

        previous_hash = d.pop("previous_hash")

        registration_digest = d.pop("registration_digest")

        release_manifest_digest = d.pop("release_manifest_digest")

        publisher_id = d.pop("publisher_id")

        node_id = d.pop("node_id")

        recorded_at = d.pop("recorded_at")

        release_entry = cls(
            sequence=sequence,
            previous_hash=previous_hash,
            registration_digest=registration_digest,
            release_manifest_digest=release_manifest_digest,
            publisher_id=publisher_id,
            node_id=node_id,
            recorded_at=recorded_at,
        )

        return release_entry
