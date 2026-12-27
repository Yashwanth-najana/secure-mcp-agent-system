\# MCP Server and Client - Demo Documentation



\## 1. Overview



This document describes the execution and demonstration of the AWS DevOps MCP Server and Client project.



The Python MCP client connects to the local MCP server using STDIO transport and demonstrates tools, resources, prompts, Roots configuration, and error handling.



\## 2. Environment



\- Python 3.14

\- FastMCP 4.2.11

\- MCP 2.4.1

\- Windows with Git Bash

\- STDIO transport



\## 3. Start the Application



Activate the virtual environment and execute:



```bash

python -m client.main

```



The client automatically starts the MCP server as a subprocess.



\## 4. Tool Discovery



The client successfully discovers three MCP tools:



1\. `search\_aws\_knowledge`

2\. `get\_aws\_service\_details`

3\. `analyze\_devops\_issue`



\## 5. Resource Discovery



The client discovers two MCP resources:



1\. `aws://knowledge/services`

2\. `aws://knowledge/troubleshooting`



Both resources are successfully read by the client.



\## 6. Prompt Discovery



The client discovers and retrieves the following prompt:



\- `troubleshoot\_aws\_issue`



The prompt provides structured AWS and DevOps troubleshooting guidance.



\## 7. Tool Execution



The demonstration successfully executes:



\- EC2 service details retrieval.

\- Amazon S3 knowledge search.

\- Kubernetes CrashLoopBackOff troubleshooting.



\## 8. Error Handling



The client tests invalid inputs:



\- Unknown AWS service ID.

\- Empty AWS knowledge search query.

\- Empty troubleshooting query.



The server returns structured error responses instead of exposing internal exceptions.



\## 9. MCP Roots



The client configures the project directory as an MCP Root.



This advertises the project directory as a filesystem boundary to the server. It does not independently enforce operating system filesystem permissions.



\## 10. Expected Result



The demonstration completes successfully and displays:



`MCP CLIENT DEMONSTRATION COMPLETE`



The successful execution verifies the client-server connection, capability discovery, tool execution, resource reading, prompt retrieval, and error handling.



\## 11. Conclusion



The project demonstrates a functional local MCP server and client using Python and FastMCP.



It implements MCP tools, resources, prompts, STDIO communication, Roots configuration, input validation, and structured error handling.

