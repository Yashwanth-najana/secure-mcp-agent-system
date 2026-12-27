
import os
import json
import time
import hmac
import hashlib
import base64
import argparse


def base64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def generate_token(subject: str, client_id: str, expires_in: int = 3600) -> str:
    secret = os.environ.get("MCP_AUTH_SECRET")

    if not secret or len(secret.encode("utf-8")) < 32:
        raise RuntimeError(
            "MCP_AUTH_SECRET must contain at least 32 bytes."
        )

    if not subject.strip() or not client_id.strip():
        raise ValueError("Subject and client ID are required.")

    if not 1 <= expires_in <= 86400:
        raise ValueError("Token lifetime must be between 1 and 86400 seconds.")

    payload = {
        "sub": subject,
        "client_id": client_id,
        "scopes": ["mcp:access"],
        "iat": int(time.time()),
        "exp": int(time.time()) + expires_in,
    }

    payload_bytes = json.dumps(
        payload,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")

    payload_part = base64url_encode(payload_bytes)

    signature = hmac.new(
        secret.encode("utf-8"),
        payload_part.encode("ascii"),
        hashlib.sha256,
    ).digest()

    signature_part = base64url_encode(signature)

    return f"{payload_part}.{signature_part}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate a signed MCP access token."
    )

    parser.add_argument("--subject", default="demo-user")
    parser.add_argument("--client-id", default="secure-mcp-client")
    parser.add_argument("--expires-in", type=int, default=3600)

    args = parser.parse_args()

    print(
        generate_token(
            args.subject,
            args.client_id,
            args.expires_in,
        )
    )