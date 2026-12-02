"""Bounded HTTPS transport. Credentials stay in the consumer application server."""
from __future__ import annotations
import json,ssl,re,time
from importlib.resources import files
from urllib.parse import urlsplit,quote
from typing import Any
import httpx2
from jsonschema import Draft202012Validator
from .errors import GatewayError,error_for_response

_SCHEMA=json.loads(files("opencheque").joinpath("schemas.json").read_text())
_VALIDATORS={name:Draft202012Validator({"components":_SCHEMA,"$ref":"#/components/schemas/"+name}) for name in _SCHEMA["schemas"]}
_MAX_RESPONSE=262144

class TransportError(GatewayError):
    """The request may have reached the Gateway. Never infer zero billing."""
    def __init__(self,reason:str):
        super().__init__(0,"CLIENT_TRANSPORT_ERROR")
        self.reason=reason

class ProtocolError(GatewayError):
    def __init__(self):
        super().__init__(0,"CLIENT_PROTOCOL_ERROR")

def _options(base_url:str,token:str,ca_bundle:str|None,timeout:float)->dict[str,Any]:
    url=urlsplit(base_url)
    if url.scheme!="https" or not url.hostname or url.username or url.password or url.query or url.fragment or url.path not in ("","/"):
        raise ValueError("Use a trusted HTTPS Gateway origin without user information, path, query or fragment.")
    if not token or len(token)>4096 or "\r" in token or "\n" in token:
        raise ValueError("A bounded application credential is required.")
    if not 0<timeout<=120:
        raise ValueError("Timeout must be positive and at most 120 seconds.")
    return {"base_url":base_url.rstrip("/"),"headers":{"Authorization":"Bearer "+token,"Accept":"application/json"},
        "verify":ssl.create_default_context(cafile=ca_bundle),"timeout":timeout,"follow_redirects":False,"trust_env":False}

def _input(body:Any,schema:str|None)->Any:
    value=body.to_dict() if body is not None else None
    if schema and not _VALIDATORS[schema].is_valid(value):
        raise ValueError("Request does not match the Gateway schema.")
    return value

def _decode(status:int,headers:Any,raw:bytes,model:Any,schema:str)->Any:
    if not headers.get("content-type","").lower().startswith("application/json"):
        raise ProtocolError()
    try:value=json.loads(raw)
    except (ValueError,UnicodeError):raise ProtocolError() from None
    if status>=400:raise error_for_response(status,value)
    if not 200<=status<300 or not _VALIDATORS[schema].is_valid(value):raise ProtocolError()
    try:return model.from_dict(value)
    except (KeyError,ValueError,TypeError):raise ProtocolError() from None

def encode_id(value:str)->str:
    if not re.fullmatch(r"[A-Za-z0-9_:-]{3,128}",value) or not re.search(r"[A-Za-z]",value):raise ValueError("Invalid scoped identifier.")
    return quote(value,safe="")

class SyncTransport:
    def __init__(self,base_url:str,token:str,*,ca_bundle:str|None=None,timeout:float=20):
        self._timeout=timeout
        self._http=httpx2.Client(**_options(base_url,token,ca_bundle,timeout))
    def close(self)->None:self._http.close()
    def __enter__(self):return self
    def __exit__(self,*args):self.close()
    def _request(self,method:str,path:str,body:Any,request_schema:str|None,model:Any,response_schema:str)->Any:
        value=_input(body,request_schema)
        started=time.monotonic()
        try:
            with self._http.stream(method,path,json=value if body is not None else None) as response:
                raw=bytearray()
                for chunk in response.iter_bytes():
                    if time.monotonic()-started>self._timeout:raise TransportError("TIMEOUT")
                    if len(raw)+len(chunk)>_MAX_RESPONSE:raise TransportError("RESPONSE_TOO_LARGE")
                    raw.extend(chunk)
                return _decode(response.status_code,response.headers,raw,model,response_schema)
        except httpx2.TimeoutException:raise TransportError("TIMEOUT") from None
        except httpx2.HTTPError:raise TransportError("NETWORK") from None

class AsyncTransport:
    def __init__(self,base_url:str,token:str,*,ca_bundle:str|None=None,timeout:float=20):
        self._timeout=timeout
        self._http=httpx2.AsyncClient(**_options(base_url,token,ca_bundle,timeout))
    async def aclose(self)->None:await self._http.aclose()
    async def __aenter__(self):return self
    async def __aexit__(self,*args):await self.aclose()
    async def _request(self,method:str,path:str,body:Any,request_schema:str|None,model:Any,response_schema:str)->Any:
        value=_input(body,request_schema)
        started=time.monotonic()
        try:
            async with self._http.stream(method,path,json=value if body is not None else None) as response:
                raw=bytearray()
                async for chunk in response.aiter_bytes():
                    if time.monotonic()-started>self._timeout:raise TransportError("TIMEOUT")
                    if len(raw)+len(chunk)>_MAX_RESPONSE:raise TransportError("RESPONSE_TOO_LARGE")
                    raw.extend(chunk)
                return _decode(response.status_code,response.headers,raw,model,response_schema)
        except httpx2.TimeoutException:raise TransportError("TIMEOUT") from None
        except httpx2.HTTPError:raise TransportError("NETWORK") from None
