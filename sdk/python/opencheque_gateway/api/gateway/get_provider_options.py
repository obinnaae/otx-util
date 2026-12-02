from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.error_response import ErrorResponse
from ...models.provider_choices import ProviderChoices
from ...models.provider_options_request import ProviderOptionsRequest
from ...types import Response


def _get_kwargs(
    id: str,
    *,
    body: ProviderOptionsRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v1/cases/{id}/provider-options".format(
            id=quote(str(id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> ErrorResponse | ProviderChoices:
    if response.status_code == 200:
        response_200 = ProviderChoices.from_dict(response.json())

        return response_200

    response_default = ErrorResponse.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[ErrorResponse | ProviderChoices]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    id: str,
    *,
    client: AuthenticatedClient,
    body: ProviderOptionsRequest,
) -> Response[ErrorResponse | ProviderChoices]:
    """List provider choices for the human consent component

     Human application credentials only. Agent credentials cannot use this operation. Hosted agent
    approval stays out of band; the human application may still decline an unused hosted case. The
    application server must authorise the human's ownership of the case.

    Args:
        id (str):
        body (ProviderOptionsRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | ProviderChoices]
    """

    kwargs = _get_kwargs(
        id=id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    id: str,
    *,
    client: AuthenticatedClient,
    body: ProviderOptionsRequest,
) -> ErrorResponse | ProviderChoices | None:
    """List provider choices for the human consent component

     Human application credentials only. Agent credentials cannot use this operation. Hosted agent
    approval stays out of band; the human application may still decline an unused hosted case. The
    application server must authorise the human's ownership of the case.

    Args:
        id (str):
        body (ProviderOptionsRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | ProviderChoices
    """

    return sync_detailed(
        id=id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    id: str,
    *,
    client: AuthenticatedClient,
    body: ProviderOptionsRequest,
) -> Response[ErrorResponse | ProviderChoices]:
    """List provider choices for the human consent component

     Human application credentials only. Agent credentials cannot use this operation. Hosted agent
    approval stays out of band; the human application may still decline an unused hosted case. The
    application server must authorise the human's ownership of the case.

    Args:
        id (str):
        body (ProviderOptionsRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | ProviderChoices]
    """

    kwargs = _get_kwargs(
        id=id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    id: str,
    *,
    client: AuthenticatedClient,
    body: ProviderOptionsRequest,
) -> ErrorResponse | ProviderChoices | None:
    """List provider choices for the human consent component

     Human application credentials only. Agent credentials cannot use this operation. Hosted agent
    approval stays out of band; the human application may still decline an unused hosted case. The
    application server must authorise the human's ownership of the case.

    Args:
        id (str):
        body (ProviderOptionsRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | ProviderChoices
    """

    return (
        await asyncio_detailed(
            id=id,
            client=client,
            body=body,
        )
    ).parsed
