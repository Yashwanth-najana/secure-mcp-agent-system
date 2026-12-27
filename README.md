
# Secure MCP Agent System

A security-focused Model Context Protocol (MCP) server and client built with Python and FastMCP, demonstrating authenticated agent communication, input validation, knowledge-base protection, and human-in-the-loop approval.

## Project Overview

This project demonstrates how to build a secure MCP-based AWS DevOps knowledge assistant.

The application provides:
- Authenticated MCP client-server communication.
- HMAC-SHA256 signed bearer-token authentication.
- AWS service knowledge retrieval.
- DevOps troubleshooting assistance.
- MCP tools, resources, and prompts.
- Prompt-injection input validation.
- Knowledge-base schema validation.
- Human-in-the-loop approval for sensitive operations.
- Automated security testing.

The project is designed as a security-focused prototype. It does not execute actual AWS infrastructure modifications.

## Architecture

The application uses Streamable HTTP for communication between the Python MCP client and server.

See the architecture diagram:

[Architecture Diagram](docs/architecture.mmd)

## Technology Stack

- Python 3
- FastMCP 4.2.11
- Model Context Protocol (MCP)
- Streamable HTTP
- HMAC-SHA256
- JSON
- Python unittest
- Git and GitHub

## Project Structure

```text
secure-mcp-agent-system/
├── client/
│   ├── __init__.py
│   └── main.py
├── server/
│   ├── __init__.py
│   ├── main.py
│   ├── auth.py
│   ├── tools.py
│   ├── security.py
│   ├── approval.py
│   ├── resources.py
│   ├── prompts.py
│   └── data/
│       ├── aws_services.json
│       └── troubleshooting.json
├── scripts/
│   └── generate_token.py
├── tests/
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_security.py
│   ├── test_tools.py
│   └── test_approval.py
├── docs/
│   ├── architecture.mmd
│   ├── enterprise-mcp-architecture.mmd
│   ├── SECURITY.md
│   └── DEMO.md
├── requirements.txt
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.10 or later
- Git
- Git Bash or a compatible terminal
- Internet connection for installing Python dependencies

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/secure-mcp-agent-system.git

cd secure-mcp-agent-system
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment in Git Bash:

```bash
source .venv/Scripts/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Authentication Configuration

The server requires an HMAC signing secret.

Generate a random secret of at least 32 bytes:

```bash
export MCP_AUTH_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

Keep this secret private.

Do not commit authentication secrets or generated tokens to GitHub.

## Running the Application

Start the MCP server:

```bash
python -m server.main
```

The server listens on:

```text
http://127.0.0.1:8000/mcp
```

Keep the server running.

Open a second terminal and navigate to the project directory.

Activate the virtual environment:

```bash
source .venv/Scripts/activate
```

Set the same MCP_AUTH_SECRET value used by the server in this second terminal.

Run the MCP client:

```bash
python -m client.main
```

The client connects to the authenticated MCP server and demonstrates the available capabilities.

Note: The client and server must use the same signing secret. Do not generate a different secret for the client.

## MCP Capabilities

### 1. MCP Tools

The server provides the following knowledge and approval tools:

| Tool | Description |
|---|---|
| search_aws_knowledge | Search AWS service knowledge |
| get_aws_service_details | Retrieve AWS service details |
| analyze_devops_issue | Find DevOps troubleshooting guidance |
| request_infrastructure_change | Create a pending infrastructure approval request |
| approve_infrastructure_change | Record explicit human approval |

### 2. MCP Resources

The server exposes:

- `aws://knowledge/services`
- `aws://knowledge/troubleshooting`

Resources return validated local knowledge-base content.

### 3. MCP Prompts

The server provides a reusable secure troubleshooting prompt that instructs the assistant to treat retrieved content as untrusted reference data.

## Security Features

### Authentication

- HMAC-SHA256 signed bearer tokens.
- Signature verification.
- Token expiration validation.
- Required `mcp:access` scope.
- Constant-time signature comparison.

### Input Validation

- Unicode NFKC normalization.
- Empty-input rejection.
- Input length restrictions.
- Control-character detection.
- Suspicious instruction-pattern detection.

### Knowledge-Base Protection

- Dataset filename allowlisting.
- Strict JSON schema validation.
- Required-field validation.
- Unexpected-field rejection.
- Knowledge-base text validation.

### Human-in-the-Loop Approval

- Allowlisted infrastructure operations.
- Unique approval request identifiers.
- Five-minute request expiration.
- Exact human approval phrase.
- Rejection of incorrect and reused approvals.

Sensitive operations are not executed. The application only records approval.

## Security Documentation

For detailed security information, see:

[Security Documentation](docs/SECURITY.md)

The documentation includes:
- Trust boundaries.
- Data flows.
- Threat model.
- Security risks and mitigations.
- Authentication design.
- Input validation.
- Human approval workflow.
- Security limitations.

## Running Tests

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

The project includes tests for:

- Authentication.
- Expired and tampered tokens.
- Input sanitization.
- Prompt-injection detection.
- Knowledge-base validation.
- Malicious dataset content.
- Approval workflow.
- Approval expiration and reuse prevention.

Compile all Python modules:

```bash
python -m compileall -q server client scripts tests
```

## Current Test Results

The project has passed 27 automated tests:

| Test Category | Passed |
|---|---:|
| Authentication | 4 |
| Input Security | 7 |
| Knowledge-Base Validation | 8 |
| Human Approval | 8 |
| **Total** | **27** |

## Security Limitations

This project is a security-focused prototype, not a fully production-ready security platform.

Known limitations:

- Custom HMAC authentication is not a complete OAuth 2.1 implementation.
- Local HTTP communication does not provide TLS encryption.
- Prompt-injection detection uses heuristic patterns and is not comprehensive.
- Approval requests are stored in memory.
- Approval records are lost when the server restarts.
- Infrastructure operations are simulated and not executed against AWS.
- Production-grade role-based access control and persistent audit storage are not implemented.

See [SECURITY.md](docs/SECURITY.md) for recommended production improvements.

## Future Improvements

- Integrate a standardized OAuth 2.1 authorization solution.
- Add TLS for remote MCP communication.
- Implement role-based access control.
- Store approval records in a persistent database.
- Integrate least-privilege AWS IAM roles.
- Add centralized audit logging.
- Add dependency and container vulnerability scanning.

## Author

Developed as a hands-on project to demonstrate secure MCP server and client development, agent security controls, and AWS DevOps knowledge integration.

## AI Agent Security & Threat Modeling Assessment

This repository includes a security review of the MCP-based agent system.

### Security Review Documents

1. [Architecture Decision Record](docs/SECURITY_REVIEW/ADR-001-SECURITY-ARCHITECTURE.md)
2. [STRIDE Threat Model](docs/SECURITY_REVIEW/STRIDE-THREAT-MODEL.md)
3. [Governance Policy Matrix](docs/SECURITY_REVIEW/GOVERNANCE-POLICY-MATRIX.md)
4. [Incident Response Runbook](docs/SECURITY_REVIEW/INCIDENT-RESPONSE-RUNBOOK.md)
5. [Monitoring Signals and Alerts](docs/SECURITY_REVIEW/MONITORING-AND-ALERTS.md)

The review documents system principals, trust boundaries, data classifications, six STRIDE threat categories, governance controls, incident response procedures, and monitoring recommendations.

**Assessment scope:** Security architecture review and threat modeling for an MCP-based agent system.