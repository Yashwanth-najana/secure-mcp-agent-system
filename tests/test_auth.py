
import os
import time
import json
import hmac
import hashlib
import base64
import asyncio
import unittest

from server.auth import HMACTokenVerifier
from scripts.generate_token import generate_token


def encode_payload(payload):
    raw = json.dumps(
        payload,
        separators=(",", ":"),
        sort_keys=True,
    ).encode()

    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def create_expired_token(secret):
    payload = {
        "sub": "demo-user",
        "client_id": "test-client",
        "scopes": ["mcp:access"],
        "iat": int(time.time()) - 100,
        "exp": int(time.time()) - 10,
    }

    payload_part = encode_payload(payload)

    signature = hmac.new(
        secret.encode(),
        payload_part.encode("ascii"),
        hashlib.sha256,
    ).digest()

    signature_part = base64.urlsafe_b64encode(
        signature
    ).rstrip(b"=").decode()

    return f"{payload_part}.{signature_part}"


class AuthenticationTests(unittest.TestCase):

    def setUp(self):
        os.environ["MCP_AUTH_SECRET"] = "test-secret-" + ("x" * 40)
        self.secret = os.environ["MCP_AUTH_SECRET"]
        self.verifier = HMACTokenVerifier()

    def test_valid_token(self):
        token = generate_token("demo-user", "test-client")
        result = asyncio.run(self.verifier.verify_token(token))

        self.assertIsNotNone(result)
        self.assertEqual(result.client_id, "test-client")

    def test_tampered_token(self):
        token = generate_token("demo-user", "test-client")
        payload, signature = token.split(".")

        altered_signature = (
            ("A" if signature[0] != "A" else "B")
            + signature[1:]
        )

        result = asyncio.run(
            self.verifier.verify_token(
                f"{payload}.{altered_signature}"
            )
        )

        self.assertIsNone(result)

    def test_expired_token(self):
        token = create_expired_token(self.secret)

        result = asyncio.run(self.verifier.verify_token(token))

        self.assertIsNone(result)

    def test_invalid_format(self):
        result = asyncio.run(
            self.verifier.verify_token("invalid-token")
        )

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main(verbosity=2)