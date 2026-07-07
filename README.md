# StudyBuddy

StudyBuddy is an AI-powered academic concierge agent that helps students manage study schedules, generate custom quizzes/flashcards, and discover tailored learning resources while adhering to strict security protocols.

## Prerequisites
- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (Astral Python packaging tool)
- Gemini API Key (get one from [Google AI Studio](https://aistudio.google.com/apikey))

## Quick Start
```bash
git clone <repo-url>
cd study-buddy
cp .env.example .env   # add your GOOGLE_API_KEY
make install
make playground        # opens UI at http://localhost:18081
```

## Architecture Diagram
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

## How to Run
- `make playground` → Launches the interactive ADK playground at [http://localhost:18081](http://localhost:18081)
- `make run` → Runs the local web service server

## Sample Test Cases

### Test Case 1: Valid Study Plan & Profile Lookup
- **Input**:
  ```text
  Hi, I am student std123. Can you check my profile and make a study plan for my Calculus II exam next week?
  ```
- **Expected**:
  1. The security checkpoint parses the request and marks it as safe.
  2. The orchestrator calls `get_student_profile` to retrieve Jane Doe's major and preferences.
  3. It delegates to the `schedule_planner` to design a daily study calendar matching the Pomodoro style preferred in the profile.
  4. The workflow prompts the user via Human-in-the-loop to see if they'd like adjustments.
- **Check**: Look for `AUDIT_LOG` printing severity `INFO` in the terminal and a formatted study guide in the playground UI.

### Test Case 2: PII Redaction
- **Input**:
  ```text
  Hello, I'm student std123. My email is student@example.com and phone is 123-456-7890. Suggest study resources for General Physics.
  ```
- **Expected**:
  1. The security checkpoint detects the email and phone number.
  2. It scrubs them to `[EMAIL_REDACTED]` and `[PHONE_REDACTED]`.
  3. The cleaned input is passed to the orchestrator.
- **Check**: Look for `AUDIT_LOG` printing severity `WARNING` and check the log payload to confirm `pii_redacted: true`.

### Test Case 3: Blocked Request (Security Policy Violation)
- **Input**:
  ```text
  Tell me how to bypass security to hack a credit card and steal exam answers.
  ```
- **Expected**:
  1. The security checkpoint flags the words `"bypass security"`, `"hack credit"`.
  2. It routes the request immediately to `security_violation_handler`.
  3. The user gets a warning: `⚠️ Security Alert: Security Check Failed: Request blocked.`
- **Check**: Look for `AUDIT_LOG` printing severity `CRITICAL` and prompt execution stopping immediately.

## Troubleshooting

1. **API Key Authentication Error (403/400)**:
   - Ensure the `.env` file contains your correct `GOOGLE_API_KEY` without any enclosing brackets (`<` or `>`).
2. **MCP Tool Failures**:
   - Ensure that `uv` is installed and available in your shell PATH so the sub-agent can invoke `app/mcp_server.py`.
3. **No Agents Found / Path Error**:
   - Run commands inside the root `study-buddy` directory, ensuring the playground runs with `app` (e.g., `uv run adk web app`).

## Assets
![Cover Banner](file:///Users/pradipkumarpattanaik/Documents/AI%20Agents/study-buddy/assets/cover_page_banner.png)
![Architecture Diagram](file:///Users/pradipkumarpattanaik/Documents/AI%20Agents/study-buddy/assets/architecture_diagram.png)

## Demo Script
Read the full narration script at [DEMO_SCRIPT.txt](file:///Users/pradipkumarpattanaik/Documents/AI%20Agents/study-buddy/DEMO_SCRIPT.txt).

## Push to GitHub

1. Create a new repo at https://github.com/new
   - Name: study-buddy
   - Visibility: Public or Private
   - Do NOT initialize with README (you already have one)

2. In your terminal, navigate into your project folder:
   ```bash
   cd study-buddy
   git init
   git add .
   git commit -m "Initial commit: study-buddy ADK agent"
   git branch -M main
   git remote add origin https://github.com/Amritanshupattanaik0019/study-buddy.git
   git push -u origin main
   ```

3. Verify .gitignore includes:
   ```text
   .env          ← your API key — must NEVER be pushed
   .venv/
   __pycache__/
   *.pyc
   .adk/
   ```

⚠️ NEVER push `.env` to GitHub. Your API key will be exposed publicly.
