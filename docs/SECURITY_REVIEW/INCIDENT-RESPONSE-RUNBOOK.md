\# Incident Response Runbook – Secure MCP Agent System



\*\*Project:\*\* Secure MCP-Based Agent System  

\*\*Document Type:\*\* Security Incident Response  

\*\*Status:\*\* Operational procedure



\## 1. Purpose



This runbook defines the response process for suspected prompt injection, tool poisoning, authentication compromise, and unauthorized MCP tool activity.



The objective is to contain security incidents, protect sensitive information, preserve evidence, restore trusted operation, and prevent recurrence.



\## 2. Incident Severity



| Severity | Description | Response priority |

|---|---|---|

| Critical | Confirmed credential compromise or unauthorized destructive action | Immediate containment |

| High | Confirmed tool poisoning or successful prompt injection affecting tool behavior | Urgent investigation |

| Medium | Repeated suspicious requests or authentication failures | Investigate and monitor |

| Low | Blocked malicious input without evidence of compromise | Record and review |



\## 3. Incident Response Lifecycle



\### Phase 1: Detection



Identify suspicious activity through:

\- Repeated authentication failures.

\- Invalid or tampered tokens.

\- Prompt-injection validation errors.

\- Unexpected knowledge-base changes.

\- Unusual tool invocation patterns.

\- Invalid or repeated approval attempts.

\- Unexpected server errors or request spikes.



\### Phase 2: Containment



For suspected prompt injection:

1\. Stop processing the affected request.

2\. Do not execute tools based on suspicious instructions.

3\. Preserve the relevant request ID and security logs.

4\. Temporarily restrict the affected client if malicious activity continues.

5\. Review whether any tool was invoked before detection.



For suspected tool poisoning:

1\. Stop using the affected dataset.

2\. Restrict access to the affected knowledge-base file.

3\. Preserve a copy of the suspicious file for investigation.

4\. Compare it with a trusted version.

5\. Restore a verified clean dataset before resuming access.



For suspected token compromise:

1\. Stop accepting the compromised credential.

2\. Rotate the HMAC authentication secret.

3\. Generate new client tokens.

4\. Review authentication and access logs.

5\. Verify that unauthorized clients can no longer access the server.



For suspected unauthorized tool execution:

1\. Stop the affected operation or service where safe.

2\. Restrict access to the relevant tool.

3\. Identify the request and approval records.

4\. Determine whether an actual infrastructure change occurred.

5\. Escalate to the infrastructure administrator.



\### Phase 3: Investigation



Collect and review:

\- Incident timestamp.

\- Request and correlation IDs.

\- Authenticated client identity.

\- Tool names and arguments, with sensitive values redacted.

\- Authentication failures.

\- Approval requests and outcomes.

\- Knowledge-base file changes.

\- Relevant server errors.



Determine:

\- What happened?

\- Which assets were affected?

\- Was sensitive information exposed?

\- Was a tool executed?

\- Was human approval bypassed?

\- Is the incident ongoing?



\### Phase 4: Eradication



\- Remove malicious or poisoned data.

\- Correct vulnerable validation logic.

\- Revoke compromised credentials.

\- Remove unauthorized access.

\- Patch affected dependencies where necessary.

\- Strengthen the relevant security controls.



\### Phase 5: Recovery



1\. Restore trusted configuration and datasets.

2\. Generate and validate new credentials.

3\. Restart the service if necessary.

4\. Run the automated security test suite.

5\. Verify authentication and approval controls.

6\. Resume access gradually while monitoring activity.



\### Phase 6: Lessons Learned



Document:

\- Incident summary.

\- Root cause.

\- Business and technical impact.

\- Detection effectiveness.

\- Containment and recovery actions.

\- Security control improvements.

\- Preventive actions and owners.



\## 4. Evidence Preservation



\- Preserve logs and relevant configuration securely.

\- Record timestamps and incident identifiers.

\- Maintain restricted access to investigation evidence.

\- Do not include live tokens, passwords, or HMAC secrets in incident reports.

\- Preserve suspicious datasets separately from trusted production data.



\## 5. Recovery Validation Checklist



\- \[ ] Compromised credentials revoked or rotated.

\- \[ ] Malicious inputs and poisoned data contained.

\- \[ ] Unauthorized tool access investigated.

\- \[ ] Trusted datasets restored.

\- \[ ] Authentication tests pass.

\- \[ ] Input validation tests pass.

\- \[ ] Approval tests pass.

\- \[ ] No unauthorized infrastructure changes remain.

\- \[ ] Incident report completed.



\## 6. Prototype Limitations



The current prototype uses local application logging and in-memory approval records. It does not provide persistent audit storage, automated incident containment, credential revocation infrastructure, or centralized security monitoring.



These capabilities must be added before production deployment.



\## 7. Escalation



Critical incidents involving credential exposure, sensitive data disclosure, or unauthorized infrastructure changes must be escalated to the system administrator and the relevant security or infrastructure response team immediately.

