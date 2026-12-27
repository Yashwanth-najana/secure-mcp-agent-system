\# ADR-001: Security Architecture Decision Record



\*\*Project:\*\* Secure MCP-Based Agent System  

\*\*Status:\*\* Accepted  

\*\*Date:\*\* 2026-12-27



\## 1. Context



The system provides an AI-assisted AWS DevOps knowledge service using the Model Context Protocol (MCP). It accepts client requests, authenticates clients, validates inputs, accesses a controlled knowledge base, and supports human approval for sensitive infrastructure operations.



The architecture must protect authentication credentials, prevent unauthorized tool invocation, reduce prompt-injection and tool-poisoning risks, and ensure sensitive operations require explicit approval.



\## 2. System Principals



| Principal | Responsibility | Trust level |

|---|---|---|

| Human user | Submits requests and approves sensitive operations | External |

| MCP client | Sends authenticated requests to the server | Partially trusted |

| MCP server | Authenticates requests and exposes approved tools | Trusted computing component |

| Authentication verifier | Validates HMAC-signed bearer tokens | Trusted security component |

| Knowledge base | Supplies AWS and DevOps reference data | Untrusted until validated |

| Administrator | Manages configuration, secrets, and deployment | Privileged |



\## 3. Trust Boundaries



1\. \*\*User–Client boundary:\*\* User-provided content is untrusted and must be validated.

2\. \*\*Client–Server boundary:\*\* Requests cross an HTTP boundary and require authentication.

3\. \*\*Authentication boundary:\*\* HMAC signature, expiration, client identity, and required scopes are verified.

4\. \*\*Tool execution boundary:\*\* Tool arguments are validated before processing.

5\. \*\*Knowledge-base boundary:\*\* Retrieved JSON records are schema-validated and treated as untrusted information.

6\. \*\*Approval boundary:\*\* Sensitive operations require a separate explicit human approval step.



\## 4. Data Classification



| Classification | Examples | Protection |

|---|---|---|

| Public | General AWS service information | Integrity validation |

| Internal | Architecture documentation and troubleshooting records | Controlled access |

| Confidential | Authentication metadata and operational logs | Restricted access and secure handling |

| Restricted | HMAC secrets, bearer tokens, and customer PII | Never commit to Git; minimize exposure |



\## 5. Architecture Decisions



\### Decision 1: Authenticated MCP communication



Use custom HMAC-SHA256 signed bearer tokens with expiration and scope validation.



\*\*Reason:\*\* Verify token integrity and restrict access to authenticated clients.



\*\*Limitation:\*\* This implementation is not a complete OAuth 2.1 authorization server.



\### Decision 2: Input validation



Use Unicode normalization, length restrictions, control-character checks, and heuristic prompt-injection detection.



\*\*Reason:\*\* Reduce malicious or malformed input reaching tools.



\*\*Limitation:\*\* Pattern-based filtering cannot detect every prompt-injection attack.



\### Decision 3: Knowledge-base validation



Allow only approved JSON datasets and enforce required fields, types, and schema restrictions.



\*\*Reason:\*\* Reduce malformed and unexpected tool data.



\### Decision 4: Human-in-the-loop approval



Require an exact approval phrase for sensitive simulated infrastructure operations.



\*\*Reason:\*\* Prevent unapproved destructive operations.



\*\*Limitation:\*\* Approval state is stored in memory and the project does not execute real AWS changes.



\## 6. Security Consequences



\*\*Positive consequences\*\*

\- Authenticated client access.

\- Reduced malformed-input and injection risks.

\- Controlled knowledge-base access.

\- Explicit approval for sensitive simulated operations.

\- Documented trust boundaries and security responsibilities.



\*\*Known limitations\*\*

\- No full OAuth 2.1 implementation.

\- No mutual TLS.

\- No persistent approval audit store.

\- No production-grade distributed rate limiting.

\- No guarantee of complete prompt-injection prevention.



\## 7. Final Decision



The current architecture is suitable as a security-focused educational MCP prototype. Production deployment requires stronger identity management, authorization, audit logging, output inspection, persistent approval workflows, and operational monitoring.

