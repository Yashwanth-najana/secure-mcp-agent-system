
import os
import json
import time
import hmac
import hashlib
import base64
import logging
import binascii

from fastmcp.server.auth import TokenVerifier, AccessToken

logger = logging.getLogger(__name__)

REQUIRED_SCOPE = "mcp:access"


def base64url_decode(value: str) -> bytes:
    """Decode a Base64 URL-safe string."""
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


class HMACTokenVerifier(TokenVerifier):
    """Verify signed MCP access tokens using HMAC-SHA256."""

    def __init__(self):
        secret = os.environ.get("MCP_AUTH_SECRET")

        if not secret or len(secret.encode("utf-8")) < 32:
            raise RuntimeError(
                "MCP_AUTH_SECRET must contain at least 32 bytes."
            )

        self.secret = secret.encode("utf-8")

        super().__init__(
            base_url="http://127.0.0.1:8000",
            required_scopes=[REQUIRED_SCOPE],
        )

    async def verify_token(self, token: str) -> AccessToken | None:
        """Validate token signature, claims, scope, and expiry."""

        logger.info(
            "Token verification invoked; token length=%s",
            len(token),
        )

        try:
            # 1. Validate token structure
            parts = token.split(".")

            if len(parts) != 2:
                logger.warning("Token rejected: invalid structure")
                return None

            payload_part, signature_part = parts

            # 2. Decode token components
            payload_bytes = base64url_decode(payload_part)
            supplied_signature = base64url_decode(signature_part)

            # 3. Calculate expected HMAC signature
            expected_signature = hmac.new(
                self.secret,
                payload_part.encode("ascii"),
                hashlib.sha256,
            ).digest()

            # 4. Compare signatures securely
            if not hmac.compare_digest(
                supplied_signature,
                expected_signature,
            ):
                logger.warning("Token rejected: signature mismatch")
                return None

            logger.info("Token signature verified")

            # 5. Decode JSON payload
            payload = json.loads(payload_bytes)

            if not isinstance(payload, dict):
                logger.warning("Token rejected: invalid payload")
                return None

            # 6. Extract claims
            subject = payload.get("sub")
            client_id = payload.get("client_id")
            scopes = payload.get("scopes")
            expires_at = payload.get("exp")

            # 7. Validate subject
            if not isinstance(subject, str) or not subject:
                logger.warning("Token rejected: invalid subject")
                return None

            # 8. Validate client ID
            if not isinstance(client_id, str) or not client_id:
                logger.warning("Token rejected: invalid client ID")
                return None

            # 9. Validate scopes
            if not isinstance(scopes, list):
                logger.warning("Token rejected: invalid scopes")
                return None

            if not all(isinstance(scope, str) for scope in scopes):
                logger.warning("Token rejected: invalid scope format")
                return None

            if REQUIRED_SCOPE not in scopes:
                logger.warning("Token rejected: required scope missing")
                return None

            # 10. Validate expiry
            if type(expires_at) is not int:
                logger.warning("Token rejected: invalid expiry format")
                return None

            if expires_at <= int(time.time()):
                logger.warning("Token rejected: expired")
                return None

            # 11. Create FastMCP AccessToken
            access_token = AccessToken(
                token=token,
                client_id=client_id,
                subject=subject,
                scopes=scopes,
                expires_at=expires_at,
                claims=payload,
            )

            logger.info(
                "Token verification successful for client_id=%s",
                client_id,
            )

            return access_token

        except (
            ValueError,
            TypeError,
            KeyError,
            UnicodeDecodeError,
            json.JSONDecodeError,
            binascii.Error,
        ) as exc:
            logger.warning(
                "Token rejected: %s",
                type(exc).__name__,
            )
            return None

        except Exception as exc:
            logger.error(
                "Unexpected token verification error: %s",
                type(exc).__name__,
            )
            return None