from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="OpenCase")


@_attrs_define
class OpenCase:
    """
    Attributes:
        subject_ref (str):
        purpose (str):
        publisher_id (str | Unset):
        offering_ids (list[str] | Unset):
        optional_offering_ids (list[str] | Unset):
        locale (str | Unset):
        program_ids (list[str] | Unset):
        hosted_consent (bool | Unset): Send a private Opencheque approval link to the registered contact. The
            application can poll case status. Default: False.
    """

    subject_ref: str
    purpose: str
    publisher_id: str | Unset = UNSET
    offering_ids: list[str] | Unset = UNSET
    optional_offering_ids: list[str] | Unset = UNSET
    locale: str | Unset = UNSET
    program_ids: list[str] | Unset = UNSET
    hosted_consent: bool | Unset = False

    def to_dict(self) -> dict[str, Any]:
        subject_ref = self.subject_ref

        purpose = self.purpose

        publisher_id = self.publisher_id

        offering_ids: list[str] | Unset = UNSET
        if not isinstance(self.offering_ids, Unset):
            offering_ids = self.offering_ids

        optional_offering_ids: list[str] | Unset = UNSET
        if not isinstance(self.optional_offering_ids, Unset):
            optional_offering_ids = self.optional_offering_ids

        locale = self.locale

        program_ids: list[str] | Unset = UNSET
        if not isinstance(self.program_ids, Unset):
            program_ids = self.program_ids

        hosted_consent = self.hosted_consent

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "subject_ref": subject_ref,
                "purpose": purpose,
            }
        )
        if publisher_id is not UNSET:
            field_dict["publisher_id"] = publisher_id
        if offering_ids is not UNSET:
            field_dict["offering_ids"] = offering_ids
        if optional_offering_ids is not UNSET:
            field_dict["optional_offering_ids"] = optional_offering_ids
        if locale is not UNSET:
            field_dict["locale"] = locale
        if program_ids is not UNSET:
            field_dict["program_ids"] = program_ids
        if hosted_consent is not UNSET:
            field_dict["hosted_consent"] = hosted_consent

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        subject_ref = d.pop("subject_ref")

        purpose = d.pop("purpose")

        publisher_id = d.pop("publisher_id", UNSET)

        offering_ids = cast(list[str], d.pop("offering_ids", UNSET))

        optional_offering_ids = cast(list[str], d.pop("optional_offering_ids", UNSET))

        locale = d.pop("locale", UNSET)

        program_ids = cast(list[str], d.pop("program_ids", UNSET))

        hosted_consent = d.pop("hosted_consent", UNSET)

        open_case = cls(
            subject_ref=subject_ref,
            purpose=purpose,
            publisher_id=publisher_id,
            offering_ids=offering_ids,
            optional_offering_ids=optional_offering_ids,
            locale=locale,
            program_ids=program_ids,
            hosted_consent=hosted_consent,
        )

        return open_case
