
import logging

from fastmcp import FastMCP

from server.auth import HMACTokenVerifier

from server.tools import (
    search_aws_knowledge,
    get_aws_service_details,
    analyze_devops_issue,
)

from server.approval import (
    request_infrastructure_change,
    approve_infrastructure_change,
)

from server.resources import register_resources
from server.prompts import register_prompts


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    ),
)

logger = logging.getLogger("mcp_server")


mcp = FastMCP(
    name="Secure AWS DevOps MCP Server",
    instructions=(
        "Authenticated AWS DevOps knowledge assistant "
        "with human-in-the-loop approval controls."
    ),
    auth=HMACTokenVerifier(),
)


# Register knowledge tools.
mcp.tool()(search_aws_knowledge)
mcp.tool()(get_aws_service_details)
mcp.tool()(analyze_devops_issue)


# Register human approval tools.
mcp.tool()(request_infrastructure_change)
mcp.tool()(approve_infrastructure_change)


# Register resources and prompts.
register_resources(mcp)
register_prompts(mcp)


if __name__ == "__main__":
    logger.info("Starting authenticated MCP server")

    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000,
        path="/mcp",
    )