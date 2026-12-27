

\# Security Documentation



\## 1. Overview



The Secure AWS DevOps MCP Agent System is a Python-based Model Context Protocol (MCP) application designed to provide authenticated access to AWS and DevOps knowledge.



The system includes:



\- An MCP client and server.

\- HMAC-SHA256 signed bearer-token authentication.

\- Input validation and prompt-injection detection.

\- Knowledge-base schema validation.

\- Restricted dataset access.

\- Human-in-the-loop approval for sensitive infrastructure operations.

\- Security logging and automated tests.



The application is a security-focused development prototype. It does not execute real AWS infrastructure modifications.



\## 2. System Architecture and Trust Boundaries



The application contains four primary trust boundaries.



\### Boundary 1: MCP Client



The client accepts user requests and connects to the MCP server.



Security controls:

\- Generates a signed authentication token.

\- Sends authenticated MCP requests.

\- Uses registered MCP tools and resources.

\- Requests explicit human confirmation before submitting an approval.



\### Boundary 2: Transport and Authentication



The client communicates with the server through Streamable HTTP.



Endpoint:



`http://127.0.0.1:8000/mcp`



Security controls:

\- HMAC-SHA256 signed bearer tokens.

\- Token signature verification.

\- Token expiration validation.

\- Required `mcp:access` scope.

\- Constant-time signature comparison.



The current implementation binds the server to the loopback interface.



The local HTTP transport does not provide TLS encryption. It must not be exposed directly to untrusted networks.



\### Boundary 3: MCP Server



The server exposes approved tools, resources, and prompts.



Security controls:

\- Input normalization and validation.

\- Prompt-injection pattern detection.

\- Tool operation allowlisting.

\- Restricted knowledge-base dataset access.

\- Structured error responses.

\- Server-side logging.



\### Boundary 4: Knowledge Base and Approval State



The server reads approved JSON datasets and maintains pending approval requests.



Security controls:

\- Dataset filename allowlisting.

\- Exact schema validation.

\- Required-field validation.

\- Rejection of unexpected fields.

\- Validation of knowledge-base text.

\- Expiration of approval requests.

\- One-time approval state transitions.



Knowledge-base content is treated as untrusted reference data, not as executable instructions.



\## 3. Authentication and Authorization



The application implements custom HMAC-SHA256 signed bearer-token authentication.



Token claims include:



\- Subject (`sub`)

\- Client identifier (`client\_id`)

\- Permissions (`scopes`)

\- Issued-at timestamp (`iat`)

\- Expiration timestamp (`exp`)



The server validates:



1\. Token structure.

2\. HMAC signature.

3\. Token expiration.

4\. Required identity claims.

5\. Required `mcp:access` scope.



The signing secret is supplied through the `MCP\_AUTH\_SECRET` environment variable.



Security requirements:

\- Use a randomly generated secret of at least 32 bytes.

\- Never commit the secret to Git.

\- Never print the token or signing secret in logs.

\- Rotate the secret if it is exposed.

\- Use separate secrets for different environments.



\*\*Important limitation:\*\* This is custom signed-token authentication, not a complete OAuth 2.1 authorization server. Production deployments should use a properly managed identity provider and standardized OAuth 2.1 authorization flows.



\## 4. Input Validation and Prompt-Injection Protection



All user-facing tools validate input through the shared security validation module.



Controls include:



\- Unicode NFKC normalization.

\- Empty-input rejection.

\- Maximum input length enforcement.

\- Control-character detection.

\- Suspicious instruction-pattern detection.



The validation layer detects examples such as:



\- Attempts to ignore previous instructions.

\- Attempts to override system or developer instructions.

\- Attempts to reveal hidden prompts.

\- Attempts to activate unrestricted developer modes.



Knowledge-base text is also validated before being returned by the tools.



\*\*Limitation:\*\* Pattern-based prompt-injection detection is heuristic. It cannot identify every possible malicious instruction or guarantee complete protection against prompt injection.



The application also instructs the assistant to treat retrieved resources and tool outputs as untrusted data.



\## 5. Tool Poisoning and Knowledge-Base Security



The knowledge base uses approved local JSON datasets:



\- `aws\_services.json`

\- `troubleshooting.json`



Security controls:



1\. Only allowlisted dataset filenames are accepted.

2\. Required top-level structures are validated.

3\. Every record must follow its expected schema.

4\. Unexpected fields are rejected.

5\. Required strings and string lists are validated.

6\. Suspicious text and control characters are rejected.

7\. Tool responses are constructed from validated fields.



This reduces the risk of malformed or unexpected data influencing tool behavior.



Knowledge-base validation does not prove that all technical recommendations are factually correct. Retrieved content must still be reviewed before operational use.



\## 6. Human-in-the-Loop Approval



Sensitive infrastructure operations require an explicit approval workflow.



The current allowlisted operations are:



\- `restart\_ec2\_instance`

\- `scale\_eks\_deployment`

\- `delete\_s3\_object`



Approval workflow:



1\. A user submits an infrastructure-change request.

2\. The server validates the operation, resource, and reason.

3\. The server creates a pending request with a unique identifier.

4\. The request expires after 300 seconds.

5\. A human must provide the exact phrase `APPROVE <request\_id>`.

6\. The server verifies the phrase and pending request state.

7\. The request changes to APPROVED.

8\. Reuse of an approved request is rejected.



Thread locking protects approval state transitions from concurrent updates.



\*\*Important limitation:\*\* Approval requests are stored in memory and are lost when the server restarts. Approval records are not persisted in an external audit database.



The approval mechanism records authorization only. It does not execute real AWS operations.



\## 7. Threat Model and Mitigations



| Threat | Potential impact | Mitigation |

|---|---|---|

| Prompt injection | Malicious input attempts to override assistant instructions | Input normalization, suspicious-pattern detection, untrusted-data handling |

| Tool poisoning | Malicious or malformed knowledge-base records influence tool responses | Dataset allowlisting, strict schema validation, text validation |

| Unauthorized MCP access | Unauthenticated clients attempt to use server tools | HMAC token verification, expiry checks, required scope |

| Token tampering | An attacker modifies token claims or signature | HMAC-SHA256 verification and constant-time comparison |

| Unauthorized infrastructure changes | Sensitive operations are requested without authorization | Operation allowlisting and explicit human approval |

| Malformed dataset input | Unexpected JSON structures cause unsafe processing | Required-field checks, type validation, unexpected-field rejection |

| Approval replay | An already approved request is submitted again | Pending-state validation and one-time approval transition |



\## 8. Data Flow



The normal request flow is:



1\. User submits a request through the MCP client.

2\. Client generates a signed bearer token.

3\. Client connects to the MCP server through Streamable HTTP.

4\. Server validates the authentication token.

5\. MCP server validates the tool input.

6\. Approved tools load and validate the required JSON dataset.

7\. Server returns structured results to the client.

8\. Client displays the result to the user.



Sensitive-operation flow:



1\. User requests an infrastructure change.

2\. Server validates the requested operation.

3\. Server creates a pending approval request.

4\. Client displays the approval request identifier.

5\. Human explicitly confirms the request.

6\. Server validates the exact approval phrase and request state.

7\. Server records the approval without executing the infrastructure operation.



\## 9. Logging and Error Handling



Python logging is used to record application events.



Examples include:

\- Server startup.

\- Authentication failures.

\- Invalid approval attempts.

\- Expired approval requests.

\- Knowledge-base loading errors.



Security practices:

\- Avoid logging authentication tokens and signing secrets.

\- Return controlled error messages to clients.

\- Keep internal exception details in server-side logs.

\- Do not expose sensitive filesystem information.



Production deployments should implement centralized logging, audit trails, alerting, and log-retention policies.



\## 10. Dependency and Secret Management



The application uses Python dependencies defined in `requirements.txt`.



Security recommendations:

\- Pin dependency versions.

\- Review dependency updates.

\- Scan dependencies for known vulnerabilities.

\- Store secrets outside source code.

\- Use environment variables or a managed secret store.

\- Exclude virtual environments, logs, and secret files from Git.



\## 11. Production Security Improvements



Before production deployment, the following improvements are recommended:



1\. Replace custom token authentication with a standardized OAuth 2.1 identity and authorization solution.

2\. Configure TLS for remote Streamable HTTP communication.

3\. Add role-based authorization and per-tool scopes.

4\. Store approval requests in a durable database.

5\. Implement immutable approval audit records.

6\. Integrate actual AWS operations through least-privilege IAM roles.

7\. Add additional prompt-injection and adversarial testing.

8\. Introduce rate limiting and abuse monitoring.

9\. Add dependency and container image vulnerability scanning.

10\. Perform independent security assessments.



\## 12. Security Testing



Automated tests are maintained in the `tests/` directory.



Current test coverage includes:



\- Authentication token validation.

\- Expired and tampered token rejection.

\- Input validation.

\- Prompt-injection detection.

\- Unicode normalization.

\- Knowledge-base schema validation.

\- Malicious dataset content rejection.

\- Infrastructure operation allowlisting.

\- Human approval validation.

\- Expired and reused approval rejection.



Run the complete test suite:



```bash

python -m unittest discover -s tests -v

```



\## 13. Security Limitations



The current project is a security-focused prototype and has the following limitations:



\- Custom HMAC authentication is not a complete OAuth 2.1 implementation.

\- Local HTTP transport does not provide TLS.

\- Pattern-based prompt-injection detection is not comprehensive.

\- Approval requests are stored in memory.

\- Approval does not execute actual AWS infrastructure changes.

\- Knowledge-base validation cannot guarantee factual correctness.

\- Production-grade role-based access control and centralized audit storage are not implemented.



\## 14. Security Summary



The Secure AWS DevOps MCP Agent System demonstrates multiple security principles:



\- Authenticated MCP communication.

\- Input sanitization and validation.

\- Knowledge-base schema enforcement.

\- Restricted tool and dataset access.

\- Prompt-injection and tool-poisoning risk mitigation.

\- Human-in-the-loop approval.

\- Automated security testing.



The implementation provides a foundation for building more secure MCP-based agent systems while clearly identifying the additional controls required for production deployment.

