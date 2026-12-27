
import asyncio
import logging
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

from scripts.generate_token import generate_token


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger("mcp_client")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT_URI = PROJECT_ROOT.as_uri()

SERVER_URL = "http://127.0.0.1:8000/mcp"


async def demonstrate_human_approval(client):
    """Demonstrate an explicit human approval workflow."""

    print("\n--- HUMAN-IN-THE-LOOP APPROVAL ---")

    request_result = await client.call_tool(
        "request_infrastructure_change",
        {
            "operation": "restart_ec2_instance",
            "resource": "i-demo123456789",
            "reason": "Demonstration of a sensitive infrastructure operation",
        },
    )

    request_data = request_result.data

    print("\nApproval request:")
    print(request_data)

    if not request_data.get("success"):
        print("Could not create approval request.")
        return

    request_id = request_data["request_id"]

    print("\nA sensitive operation has been requested.")
    print("Operation:", request_data["operation"])
    print("Resource:", request_data["resource"])
    print("Status:", request_data["status"])
    print("Expiry:", request_data["expires_in_seconds"], "seconds")

    print("\nHuman confirmation is required.")
    print("To approve, enter exactly:")
    print(f"APPROVE {request_id}")

    human_input = input(
        "\nEnter approval phrase (or press Enter to reject): "
    ).strip()

    expected_phrase = f"APPROVE {request_id}"

    if human_input != expected_phrase:
        print("\nApproval not provided.")
        print("No infrastructure operation was executed.")
        return

    approval_result = await client.call_tool(
        "approve_infrastructure_change",
        {
            "request_id": request_id,
            "approval_phrase": human_input,
        },
    )

    print("\nApproval result:")
    print(approval_result.data)


async def main():
    """Connect to the authenticated MCP server."""

    logger.info("Generating authenticated client token...")

    token = generate_token(
        subject="demo-user",
        client_id="secure-mcp-client",
        expires_in=3600,
    )

    transport = StreamableHttpTransport(
        url=SERVER_URL,
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    logger.info("Connecting to authenticated MCP Server...")

    try:
        async with Client(
            transport,
            roots=[PROJECT_ROOT_URI],
        ) as client:

            print("\n===================================")
            print("       SECURE AWS DEVOPS MCP CLIENT")
            print("===================================")

            print("\n--- AUTHENTICATION ---")
            print("Authentication: HMAC-SHA256 Bearer Token")
            print("Client ID: secure-mcp-client")
            print("Scope: mcp:access")
            print("Status: Connected")

            print("\n--- CLIENT ROOTS ---")
            print(f"Root: {PROJECT_ROOT_URI}")

            print("\n--- DISCOVERING TOOLS ---")

            tools = await client.list_tools()

            for tool in tools:
                print(f"Tool: {tool.name}")

            print(f"Total tools discovered: {len(tools)}")

            print("\n--- DISCOVERING RESOURCES ---")

            resources = await client.list_resources()

            for resource in resources:
                print(f"Resource: {resource.uri}")

            print(f"Total resources discovered: {len(resources)}")

            print("\n--- DISCOVERING PROMPTS ---")

            prompts = await client.list_prompts()

            for prompt in prompts:
                print(f"Prompt: {prompt.name}")

            print(f"Total prompts discovered: {len(prompts)}")

            print("\n--- TOOL 1: AWS SERVICE DETAILS ---")

            ec2_result = await client.call_tool(
                "get_aws_service_details",
                {"service_id": "EC2"},
            )

            print("EC2 Details:")
            print(ec2_result.data)

            print("\n--- TOOL 2: SEARCH AWS KNOWLEDGE ---")

            search_result = await client.call_tool(
                "search_aws_knowledge",
                {
                    "query": "Amazon S3",
                    "limit": 5,
                },
            )

            print("Search Results:")
            print(search_result.data)

            print("\n--- TOOL 3: ANALYZE DEVOPS ISSUE ---")

            issue_result = await client.call_tool(
                "analyze_devops_issue",
                {"query": "CrashLoopBackOff"},
            )

            print("Troubleshooting Results:")
            print(issue_result.data)

            print("\n--- ERROR HANDLING TESTS ---")

            print("\nTest 1: Invalid AWS service ID")

            invalid_service = await client.call_tool(
                "get_aws_service_details",
                {"service_id": "UNKNOWN"},
            )

            print("Result:", invalid_service.data)

            print("\nTest 2: Empty search query")

            empty_search = await client.call_tool(
                "search_aws_knowledge",
                {
                    "query": "",
                    "limit": 5,
                },
            )

            print("Result:", empty_search.data)

            print("\nTest 3: Empty troubleshooting query")

            empty_issue = await client.call_tool(
                "analyze_devops_issue",
                {"query": ""},
            )

            print("Result:", empty_issue.data)

            print("\n--- READING AWS SERVICES RESOURCE ---")

            services_resource = await client.read_resource(
                "aws://knowledge/services"
            )

            print(services_resource)

            print("\n--- READING TROUBLESHOOTING RESOURCE ---")

            troubleshooting_resource = await client.read_resource(
                "aws://knowledge/troubleshooting"
            )

            print(troubleshooting_resource)

            print("\n--- RETRIEVING MCP PROMPT ---")

            prompt_result = await client.get_prompt(
                "troubleshoot_aws_issue",
                {
                    "issue": "Kubernetes pod CrashLoopBackOff",
                    "environment": "Production",
                },
            )

            print(prompt_result)

            await demonstrate_human_approval(client)

            print("\n===================================")
            print("  SECURE MCP CLIENT DEMONSTRATION")
            print("          COMPLETED")
            print("===================================")

    except Exception:
        logger.exception("MCP client operation failed.")
        raise


if __name__ == "__main__":
    asyncio.run(main())