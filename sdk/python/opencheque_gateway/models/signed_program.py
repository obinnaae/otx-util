from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.program import Program


T = TypeVar("T", bound="SignedProgram")


@_attrs_define
class SignedProgram:
    """
    Attributes:
        document (Program):
        manifest (str):
        environment (str):
        consumer_id (str | Unset):
        publisher_id (str | Unset):
        local_id (str | Unset):
    """

    document: Program
    manifest: str
    environment: str
    consumer_id: str | Unset = UNSET
    publisher_id: str | Unset = UNSET
    local_id: str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        document = self.document.to_dict()

        manifest = self.manifest

        environment = self.environment

        consumer_id = self.consumer_id

        publisher_id = self.publisher_id

        local_id = self.local_id

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "document": document,
                "manifest": manifest,
                "environment": environment,
            }
        )
        if consumer_id is not UNSET:
            field_dict["consumer_id"] = consumer_id
        if publisher_id is not UNSET:
            field_dict["publisher_id"] = publisher_id
        if local_id is not UNSET:
            field_dict["local_id"] = local_id

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.program import Program

        d = dict(src_dict)
        document = Program.from_dict(d.pop("document"))

        manifest = d.pop("manifest")

        environment = d.pop("environment")

        consumer_id = d.pop("consumer_id", UNSET)

        publisher_id = d.pop("publisher_id", UNSET)

        local_id = d.pop("local_id", UNSET)

        signed_program = cls(
            document=document,
            manifest=manifest,
            environment=environment,
            consumer_id=consumer_id,
            publisher_id=publisher_id,
            local_id=local_id,
        )

        return signed_program
