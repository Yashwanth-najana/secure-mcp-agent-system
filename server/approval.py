
import logging
import secrets
import threading
import time
import hmac

from server.security import (
    validate_user_text,
    InputValidationError,
)

logger = logging.getLogger("mcp_approval")

REQUEST_TTL_SECONDS = 300

ALLOWED_OPERATIONS = {
    "restart_ec2_instance",
    "scale_eks_deployment",
    "delete_s3_object",
}

_pending_requests = {}
_request_lock = threading.Lock()


def request_infrastructure_change(
    operation: str,
    resource: str,
    reason: str,
) -> dict:
    """Create a pending simulated infrastructure-change request."""

    try:
        operation = validate_user_text(
            operation,
            field_name="Operation",
            max_length=50,
        )

        resource = validate_user_text(
            resource,
            field_name="Resource",
            max_length=100,
        )

        reason = validate_user_text(
            reason,
            field_name="Reason",
            max_length=200,
        )

        if operation not in ALLOWED_OPERATIONS:
            return {
                "success": False,
                "error": "Operation is not allowlisted.",
            }

        request_id = secrets.token_urlsafe(16)
        expires_at = time.time() + REQUEST_TTL_SECONDS

        request = {
            "request_id": request_id,
            "operation": operation,
            "resource": resource,
            "reason": reason,
            "status": "PENDING",
            "created_at": time.time(),
            "expires_at": expires_at,
        }

        with _request_lock:
            _pending_requests[request_id] = request

        logger.info(
            "Infrastructure approval requested: %s",
            request_id,
        )

        return {
            "success": True,
            "request_id": request_id,
            "status": "PENDING",
            "operation": operation,
            "resource": resource,
            "reason": reason,
            "expires_in_seconds": REQUEST_TTL_SECONDS,
            "approval_required": True,
            "message": (
                "Human approval is required. "
                "No infrastructure operation has been executed."
            ),
        }

    except InputValidationError as exc:
        return {
            "success": False,
            "error": str(exc),
        }


def approve_infrastructure_change(
    request_id: str,
    approval_phrase: str,
) -> dict:
    """Approve a pending request after exact human confirmation."""

    try:
        request_id = validate_user_text(
            request_id,
            field_name="Request ID",
            max_length=100,
        )

        approval_phrase = validate_user_text(
            approval_phrase,
            field_name="Approval phrase",
            max_length=150,
        )

    except InputValidationError as exc:
        return {
            "success": False,
            "error": str(exc),
        }

    expected_phrase = f"APPROVE {request_id}"

    if not hmac.compare_digest(
        approval_phrase,
        expected_phrase,
    ):
        logger.warning(
            "Invalid approval phrase for request: %s",
            request_id,
        )

        return {
            "success": False,
            "error": "Approval phrase does not match.",
        }

    with _request_lock:
        request = _pending_requests.get(request_id)

        if request is None:
            return {
                "success": False,
                "error": "Approval request not found.",
            }

        if request["status"] != "PENDING":
            return {
                "success": False,
                "error": "Request is no longer pending.",
            }

        if time.time() > request["expires_at"]:
            request["status"] = "EXPIRED"

            logger.warning(
                "Approval request expired: %s",
                request_id,
            )

            return {
                "success": False,
                "status": "EXPIRED",
                "error": "Approval request has expired.",
            }

        request["status"] = "APPROVED"
        request["approved_at"] = time.time()

        logger.info(
            "Human approval recorded for request: %s",
            request_id,
        )

        return {
            "success": True,
            "request_id": request_id,
            "status": "APPROVED",
            "operation": request["operation"],
            "resource": request["resource"],
            "message": (
                "Human approval recorded successfully. "
                "This lab does not execute real infrastructure changes."
            ),
            "simulated_execution": "NOT_EXECUTED",
        }