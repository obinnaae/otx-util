from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="ProviderLink")


@_attrs_define
class ProviderLink:
    """
    Attributes:
        path (str):
        expires_at (int):
    """

    path: str
    expires_at: int

    def to_dict(self) -> dict[str, Any]:
        path = self.path

        expires_at = self.expires_at

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "path": path,
                "expires_at": expires_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        path = d.pop("path")

        expires_at = d.pop("expires_at")

        provider_link = cls(
            path=path,
            expires_at=expires_at,
        )

        return provider_link
