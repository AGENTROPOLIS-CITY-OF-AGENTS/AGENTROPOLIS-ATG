"""Offline, synthetic-only IP evidence reference. No routing or execution authority."""

import hashlib
import json

MAX_BYTES = 65536
PROFILE = "atg-ip-canary-p1-synthetic"
# Public, artificial control. Not a credential, secret, or production watermark.
CONTROL = b"SYNTHETIC-ATG-CONTROL: cobalt fern measures seven imaginary moons."
ALLOWED_PROVIDER = "synthetic-local"


def provider_preflight(provider: object) -> bool:
    """Only the offline test provider is eligible. Never grants execution."""
    return type(provider) is str and provider == ALLOWED_PROVIDER


def observe(payload: bytes, *, provider: str) -> dict:
    """Check exact whole-line control match; return bounded unsigned evidence.

    Input must be provided locally as a synthetic fixture. No remote acquisition,
    provider calls, code mutation, allegation, or ownership determination.
    """
    if not provider_preflight(provider):
        raise ValueError("provider is not eligible for offline fixture processing")
    if type(payload) is not bytes or not 0 < len(payload) <= MAX_BYTES:
        raise ValueError("expected bounded nonempty fixture bytes")
    # Reject invalid UTF-8 rather than normalizing, replacing, or decoding lossily.
    try:
        payload.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError("fixture must be UTF-8") from exc
    matched = CONTROL in payload.split(b"\n")
    evidence = {
        "profile": PROFILE,
        "mode": "synthetic-only",
        "provider": ALLOWED_PROVIDER,
        "artifact_sha256": hashlib.sha256(payload).hexdigest(),
        "control_sha256": hashlib.sha256(CONTROL).hexdigest(),
        "byte_length": len(payload),
        "signal": "consistent" if matched else "unknown",
        "signature_verified": False,
        "training_use_proven": False,
        "execution_authorized": False,
    }
    canonical = json.dumps(evidence, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {**evidence, "observation_sha256": hashlib.sha256(canonical).hexdigest()}
