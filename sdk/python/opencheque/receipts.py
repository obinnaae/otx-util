"""Offline evidence verification through the installed, shared Rust protocol verifier."""
import json
import subprocess

def verify_receipt(bundle: dict, receipt_id: str, *, publisher_root: str, log_root: str,
                   environment: str, trusted_releases: list[str], executable: str = "oc") -> dict:
    payload = json.dumps(dict(bundle=bundle, receipt_id=receipt_id, publisher_root=publisher_root,
                             log_root=log_root, environment=environment, trusted_releases=trusted_releases)).encode()
    if len(payload) > 1024 * 1024:
        raise ValueError("EVIDENCE_TOO_LARGE")
    result = subprocess.run([executable, "receipt", "verify-bundle"], input=payload,
                            capture_output=True, timeout=10, check=False)
    if result.returncode != 0 or len(result.stdout) > 4096:
        raise ValueError("EVIDENCE_VERIFIER_FAILED")
    value = json.loads(result.stdout)
    if not isinstance(value, dict) or not isinstance(value.get("status"), str):
        raise ValueError("EVIDENCE_VERIFIER_FAILED")
    return value
