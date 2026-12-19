"""Deterministic positive and negative controls for the IP evidence reference."""

import hashlib
import json
import unittest

from ip_canary import ALLOWED_PROVIDER, CONTROL, MAX_BYTES, observe, provider_preflight


class IPCanaryTests(unittest.TestCase):
    def check(self, payload):
        return observe(payload, provider=ALLOWED_PROVIDER)

    def test_positive_exact_line(self):
        self.assertEqual(self.check(b"prefix\n" + CONTROL + b"\nsuffix")["signal"], "consistent")

    def test_no_control_is_unknown(self):
        self.assertEqual(self.check(b"Unrelated synthetic fixture")["signal"], "unknown")

    def test_partial_and_altered_controls_are_unknown(self):
        for payload in (CONTROL[:-1], CONTROL + b"?", b"prefix " + CONTROL, CONTROL.lower(), CONTROL + b"\r"):
            with self.subTest(payload=payload):
                self.assertEqual(self.check(payload)["signal"], "unknown")

    def test_control_at_boundary(self):
        self.assertEqual(self.check(CONTROL)["signal"], "consistent")

    def test_oversize_rejected(self):
        with self.assertRaises(ValueError):
            self.check(b"x" * (MAX_BYTES + 1))

    def test_exact_limit(self):
        self.assertEqual(self.check(b"x" * MAX_BYTES)["byte_length"], MAX_BYTES)

    def test_invalid_inputs(self):
        for payload in (b"", b"\xff", "text", bytearray(b"text"), None):
            with self.subTest(kind=type(payload)):
                with self.assertRaises(ValueError):
                    self.check(payload)

    def test_offline_provider_only(self):
        self.assertTrue(provider_preflight(ALLOWED_PROVIDER))
        for provider in ("anthropic", "Anthropic", "claude", "claude-code",
                         "openwork", "openai", "unknown", " synthetic-local",
                         "SYNTHETIC-LOCAL", "", None, False, [], {}):
            with self.subTest(provider=provider):
                self.assertFalse(provider_preflight(provider))
                with self.assertRaises(ValueError):
                    observe(CONTROL, provider=provider)

    def test_no_authority_or_training_claim(self):
        for payload in (CONTROL, b"unrelated"):
            evidence = self.check(payload)
            self.assertIs(evidence["signature_verified"], False)
            self.assertIs(evidence["training_use_proven"], False)
            self.assertIs(evidence["execution_authorized"], False)
            self.assertNotIn(CONTROL.decode(), json.dumps(evidence))

    def test_receipt_determinism_and_integrity(self):
        a = self.check(CONTROL)
        b = self.check(CONTROL)
        self.assertEqual(a, b)
        self.assertNotEqual(a["observation_sha256"], self.check(CONTROL+b"\n")["observation_sha256"])
        self.assertEqual(a["artifact_sha256"], hashlib.sha256(CONTROL).hexdigest())
        digest = a.pop("observation_sha256")
        self.assertEqual(digest, hashlib.sha256(json.dumps(a,sort_keys=True,separators=(",",":")).encode()).hexdigest())


if __name__ == "__main__":
    unittest.main()
