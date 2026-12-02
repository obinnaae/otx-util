from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.provider_groups import ProviderGroups


T = TypeVar("T", bound="ProviderChoices")


@_attrs_define
class ProviderChoices:
    """
    Attributes:
        country (None | str):
        providers (None | ProviderGroups):
        status (str):
        locale (None | str):
        program (str):
    """

    country: None | str
    providers: None | ProviderGroups
    status: str
    locale: None | str
    program: str

    def to_dict(self) -> dict[str, Any]:
        from ..models.provider_groups import ProviderGroups

        country: None | str
        country = self.country

        providers: dict[str, Any] | None
        if isinstance(self.providers, ProviderGroups):
            providers = self.providers.to_dict()
        else:
            providers = self.providers

        status = self.status

        locale: None | str
        locale = self.locale

        program = self.program

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "country": country,
                "providers": providers,
                "status": status,
                "locale": locale,
                "program": program,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.provider_groups import ProviderGroups

        d = dict(src_dict)

        def _parse_country(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        country = _parse_country(d.pop("country"))

        def _parse_providers(data: object) -> None | ProviderGroups:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                providers_type_0 = ProviderGroups.from_dict(data)

                return providers_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | ProviderGroups, data)

        providers = _parse_providers(d.pop("providers"))

        status = d.pop("status")

        def _parse_locale(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        locale = _parse_locale(d.pop("locale"))

        program = d.pop("program")

        provider_choices = cls(
            country=country,
            providers=providers,
            status=status,
            locale=locale,
            program=program,
        )

        return provider_choices
