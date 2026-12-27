
import json
from fastmcp import FastMCP

from server.tools import load_dataset, KnowledgeBaseError


def register_resources(mcp: FastMCP) -> None:
    """Register knowledge base resources."""

    @mcp.resource("aws://knowledge/services")
    def aws_services() -> str:
        """Return the available AWS service knowledge."""
        try:
            return json.dumps(
                load_dataset("aws_services.json"),
                indent=2
            )
        except KnowledgeBaseError:
            return json.dumps({
                "error": "AWS service knowledge is unavailable."
            })

    @mcp.resource("aws://knowledge/troubleshooting")
    def troubleshooting_knowledge() -> str:
        """Return DevOps troubleshooting knowledge."""
        try:
            return json.dumps(
                load_dataset("troubleshooting.json"),
                indent=2
            )
        except KnowledgeBaseError:
            return json.dumps({
                "error": "Troubleshooting knowledge is unavailable."
            })