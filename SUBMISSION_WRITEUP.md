# Submission Writeup: StudyBuddy

## Problem Statement
Modern students face significant cognitive overload when trying to organize study hours, manage deadlines, and find reliable resources aligned with their specific syllabi. Traditional study planners demand tedious manual configuration, while typical LLM-powered education assistants remain disconnected from student records, rendering them incapable of personalized scheduling. Furthermore, standard LLM integrations pose critical privacy risks, frequently leaking sensitive Personally Identifiable Information (PII) like names, emails, and phone numbers to downstream API logs.

StudyBuddy addresses these limitations by serving as a secure, personal academic concierge. It orchestrates student scheduling and quiz generation by securely querying local databases via the Model Context Protocol (MCP), ensuring full context awareness without exposing private records. Crucially, a robust security checkpoint sanitizes all user inputs by redacting PII, filtering prompt injections, and enforcing domain constraints before data reaches downstream LLM services. Through this architecture, StudyBuddy offers a personalized, highly secure learning environment that eliminates manual administrative overhead for students.

## Solution Architecture
The architecture comprises a safety-filtered workflow graph that processes requests, redacting PII and filtering prompt injections before routing safe inputs to the main coordinator agent.

```mermaid
graph TD
    START((START)) --> SEC[Security Checkpoint]
    SEC -->|__DEFAULT__| ORCH[Study Orchestrator]
    SEC -->|SECURITY_EVENT| SEC_V[Security Violation Handler]
    
    subgraph Sub-Agents & Tools
        ORCH -->|AgentTool| SP[Schedule Planner]
        ORCH -->|AgentTool| QW[Quiz Wizard]
        SP -->|MCP Tools| MCP[MCP Server Tools]
        QW -->|MCP Tools| MCP
    end
    
    ORCH --> HITL_D{HITL Decision}
    HITL_D -->|NEEDS_HITL| HITL[Request User Feedback]
    HITL_D -->|SKIP_HITL| OUT[Final Output]
    HITL -->|Loop Back| ORCH
```

## Concepts Used

1. **ADK Workflow**: Designed using the Graph-based Workflow API in [app/agent.py](file:///Users/pradipkumarpattanaik/Documents/AI%20Agents/study-buddy/app/agent.py#L180-L191) to orchestrate nodes and edges.
2. **LlmAgent**: Implemented as the root `study_orchestrator` and specialist sub-agents `schedule_planner` and `quiz_wizard` in [app/agent.py](file:///Users/pradipkumarpattanaik/Documents/AI%20Agents/study-buddy/app/agent.py#L23-L85).
3. **AgentTool**: Enables the orchestrator to call specialist sub-agents as tools: `AgentTool(schedule_planner)` and `AgentTool(quiz_wizard)` in [app/agent.py](file:///Users/pradipkumarpattanaik/Documents/AI%20Agents/study-buddy/app/agent.py#L83).
4. **MCP Server**: Developed in [app/mcp_server.py](file:///Users/pradipkumarpattanaik/Documents/AI%20Agents/study-buddy/app/mcp_server.py) to provide local tool interfaces (`get_student_profile`, `search_study_resources`, `calculate_gpa`).
5. **Security Checkpoint**: Implemented as the `security_checkpoint` workflow function node in [app/agent.py](file:///Users/pradipkumarpattanaik/Documents/AI%20Agents/study-buddy/app/agent.py#L91-L133).
6. **Agents CLI**: Project scaffolded and managed using the `agents-cli` framework.

## Security Design

- **PII Scrubbing**: Uses regex to redact emails and phone numbers. This protects student privacy and ensures complying with regulatory policies by not logging credentials or contacts.
- **Prompt Injection Defense**: Scans input against keywords (e.g., `ignore previous instructions`) to block attempts to jailbreak the coordinator.
- **Domain Filter**: Filters out malicious or irrelevant commands (e.g., trying to search how to build explosives or bypass school networks) to guarantee educational focus.
- **Audit Logging**: Emits structured JSON payloads detailing the results of security evaluations (flag status, PII status, severity level).

## MCP Server Design
The server runs local stdio services defined in [app/mcp_server.py](file:///Users/pradipkumarpattanaik/Documents/AI%20Agents/study-buddy/app/mcp_server.py):
- `get_student_profile`: Connects the sub-agents with records of student majors, courses, and study preferences.
- `search_study_resources`: Retrieves educational guides, videos, and documentation based on subjects.
- `calculate_gpa`: Provides accurate numerical calculations for GPA scores based on course grade credits.

## HITL (Human-in-the-Loop) Flow
The workflow includes an interrupt point inside `request_user_feedback` using `RequestInput` to pause and query: *"Your study plan/materials have been generated! Would you like to make any adjustments, add topics, or generate a quiz for this plan?"*
This ensures that the agent does not output final material without allowing the student to specify tweaks, preventing waste of time or token resources.

## Demo Walkthrough
1. **Case 1 (Schedule/Resources)**: Student std123 asks for a plan for Calculus II. The orchestrator pulls their major and preferences, creates a customized study calendar, and prompts for feedback.
2. **Case 2 (PII Redaction)**: Student types their email and phone number. The log shows `pii_redacted: true` and blocks the credentials from passing to downstream agents.
3. **Case 3 (Security Block)**: Malicious prompt attempt is blocked immediately with a warning in the UI: `⚠️ Security Alert: Security Check Failed: Request blocked.`

## Impact / Value Statement
StudyBuddy empowers students by removing the administrative burden of scheduling and searching for resources. It offers a secure learning environment that prevents personal information leakage while providing personalized study pathways.
