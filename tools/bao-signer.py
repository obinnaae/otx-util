#!/usr/bin/env python3
"""OpenBao Transit adapter for the oc signer v1 protocol. No private-key export."""
import base64,json,re,ssl,subprocess,sys,urllib.request,urllib.error
from pathlib import Path
def b64u(value):return base64.urlsafe_b64encode(value).decode().rstrip("=")
stage="configuration"
def main():
    global stage
    config=json.loads(Path(sys.argv[1]).read_text())
    request=json.loads(sys.stdin.buffer.read(65537))
    if request.get("v")!=1 or request.get("operation") not in ("create","public","sign"):
        raise ValueError("protocol")
    name=config["key"]
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,96}",name):raise ValueError("key name")
    if not config["url"].startswith("https://"):raise ValueError("HTTPS required")
    context=ssl.create_default_context(cafile=config["ca_file"])
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=context))
    # Reject redirects: never forward workload credentials to another endpoint.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args):return None
    opener.add_handler(NoRedirect())
    def call(path,data=None,token=None,missing=False):
        headers={"Content-Type":"application/json"}
        if token:headers["X-Vault-Token"]=token
        req=urllib.request.Request(config["url"].rstrip("/")+"/v1/"+path,headers=headers,
            data=None if data is None else json.dumps(data).encode())
        try:
            with opener.open(req,timeout=10) as response:
                data=response.read(65537)
                if len(data)>65536:raise ValueError("oversized response")
                return json.loads(data) if data else {}
        except urllib.error.HTTPError as error:
            if missing and error.code==404:return None
            raise ValueError("provider request failed") from None
    if "jwt_file" in config:jwt=Path(config["jwt_file"]).read_text().strip()
    else:
        jwt=subprocess.run(config["jwt_command"],check=True,capture_output=True,text=True,timeout=10).stdout.strip()
    stage="workload authentication"
    token=call("auth/"+config.get("auth_mount","kubernetes")+"/login",{"role":config["role"],"jwt":jwt})["auth"]["client_token"]
    try:
        stage="public key lookup"
        key=call("transit/keys/"+name,token=token,missing=True)
        if key is None and request["operation"]=="create":
            stage="non-exportable key creation"
            call("transit/keys/"+name,{"type":"ed25519","exportable":False,"allow_plaintext_backup":False},token)
            stage="public key lookup"
        key=call("transit/keys/"+name,token=token)
        if key is None:raise ValueError("key missing")
        stage="key metadata validation"
        key=key["data"]
        if key["type"]!="ed25519" or key.get("exportable") or key.get("allow_plaintext_backup"):
            raise ValueError("non-exportable Ed25519 required")
        version=key["latest_version"]
        stage="public key decoding"
        public=base64.b64decode(key["keys"][str(version)]["public_key"],validate=True)
        result={"v":1,"public_key":b64u(public),"version":version}
        if request["operation"]=="sign":
            raw=base64.urlsafe_b64decode(request["input"]+"="*(-len(request["input"])%4))
            if len(raw)>32768:raise ValueError("input limit")
            signed=call("transit/sign/"+name,{"input":base64.b64encode(raw).decode(),"key_version":version},token)["data"]["signature"]
            prefix,revision,signature=signed.split(":")
            if prefix not in ("vault","bao") or revision!="v"+str(version):raise ValueError("signature version")
            result["signature"]=b64u(base64.b64decode(signature,validate=True))
        print(json.dumps(result))
    finally:
        call("auth/token/revoke-self",{},token)
if __name__=="__main__":
    try:main()
    except Exception:
        print("Signer request failed at "+stage+"; check provider policy and configuration.",file=sys.stderr)
        sys.exit(1)
