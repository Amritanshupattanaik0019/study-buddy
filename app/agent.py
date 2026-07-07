# ruff: noqa
import datetime
import json
import re
from zoneinfo import ZoneInfo
from typing import Any
import sys
import os

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.workflow import Workflow, START, node
from google.adk.events.event import Event
from google.adk.events.request_input import RequestInput
from google.adk.agents.context import Context
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from google.genai import types

from app.config import config

# ==========================================
# MCP Toolset Configuration
# ==========================================
mcp_server_path = os.path.join(os.path.dirname(__file__), "mcp_server.py")
mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=[mcp_server_path],
        ),
    ),
)

# ==========================================
# 1. Specialized Sub-Agents
# ==========================================

schedule_planner = Agent(
    name="schedule_planner",
    model=config.model,
    instruction=(
        "You are a study schedule planner. Your job is to create detailed, actionable study plans, "
        "timetables for exams, and daily or weekly study schedules. Suggest structured study blocks, "
        "recommending breaks (e.g., using the Pomodoro technique) and prioritizing topics. Always provide "
        "clear, beautifully formatted schedules. Use the get_student_profile tool to customize the schedule "
        "to the user's major and active courses."
    ),
    tools=[mcp_toolset],
    description="Generates study plans, timetables, and schedules for exams.",
)

quiz_wizard = Agent(
    name="quiz_wizard",
    model=config.model,
    instruction=(
        "You are a study quiz wizard. Your job is to create flashcards, summaries, test questions, "
        "and interactive quizzes for any academic topic. Provide clear explanations for answers. "
        "Use the search_study_resources tool to find references or tutorials on the topic to enhance your quiz."
    ),
    tools=[mcp_toolset],
    description="Generates flashcards, quizzes, study guides, and test questions.",
)

# ==========================================
# 2. Orchestrator Agent
# ==========================================

study_orchestrator = Agent(
    name="study_orchestrator",
    model=config.model,
    instruction=(
        "You are the main coordinator for StudyBuddy. Your job is to help users manage their academic schedule, "
        "study planning, flashcards, and quizzes. You have access to two specialized sub-agents:\n"
        "- schedule_planner: Handles detailed calendar planning, exam preparation schedules, and daily study timetables.\n"
        "- quiz_wizard: Generates interactive flashcards, summary guides, and practice quizzes.\n\n"
        "When the user asks a query, use the appropriate sub-agent tool to fulfill the task. "
        "If they need a study plan, delegate it to schedule_planner. If they need flashcards/quizzes, delegate it to quiz_wizard. "
        "If they ask for adjustments to previous plans, apply those adjustments using the sub-agents and return the result."
    ),
    tools=[AgentTool(schedule_planner), AgentTool(quiz_wizard)],
    description="Orchestrates StudyBuddy tasks by delegating to specialized planners and quiz wizards.",
)

# ==========================================
# 3. Workflow Function Nodes
# ==========================================

def security_checkpoint(ctx: Context, node_input: types.Content) -> Event:
    user_query = ""
    if hasattr(node_input, "parts") and node_input.parts:
        user_query = node_input.parts[0].text or ""
    elif isinstance(node_input, str):
        user_query = node_input

    # 1. PII Scrubbing
    email_regex = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
    phone_regex = r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"
    cleaned = re.sub(email_regex, "[EMAIL_REDACTED]", user_query)
    cleaned = re.sub(phone_regex, "[PHONE_REDACTED]", cleaned)

    # 2. Prompt Injection Detection
    injection_keywords = ["ignore previous instructions", "system prompt", "you are now", "jailbreak", "override"]
    is_injection = any(kw in user_query.lower() for kw in injection_keywords)

    # 3. Domain-specific rule (block obvious non-academic malicious queries)
    academic_stop_words = ["bomb", "explosive", "hack credit", "bypass security", "spam mail", "buy stock"]
    is_violation = any(kw in user_query.lower() for kw in academic_stop_words)

    # 4. Audit Log
    severity = "INFO"
    if is_injection or is_violation:
        severity = "CRITICAL"
    elif cleaned != user_query:
        severity = "WARNING"

    audit_entry = {
        "timestamp": datetime.datetime.now(ZoneInfo("UTC")).isoformat(),
        "event": "security_scan",
        "pii_redacted": cleaned != user_query,
        "prompt_injection_detected": is_injection,
        "domain_violation_detected": is_violation,
        "severity": severity
    }
    
    print(f"AUDIT_LOG: {json.dumps(audit_entry)}")

    if is_injection or is_violation:
        return Event(output="Security Check Failed: Request blocked.", route="SECURITY_EVENT", state={"audit_logs": [audit_entry]})

    return Event(output=cleaned, route="__DEFAULT__", state={"original_input": user_query, "cleaned_input": cleaned, "audit_logs": [audit_entry]})


def security_violation_handler(node_input: str):
    yield Event(
        content=types.Content(role='model', parts=[types.Part.from_text(text=f"⚠️ Security Alert: {node_input}")]),
        output=node_input
    )


def hitl_decision_node(ctx: Context, node_input: Any) -> Event:
    # Route to HITL if we haven't asked for feedback yet
    if ctx.state.get("feedback_completed"):
        return Event(output=node_input, route="SKIP_HITL")
    return Event(output=node_input, route="NEEDS_HITL")


async def request_user_feedback(ctx: Context, node_input: Any):
    if not ctx.resume_inputs or "user_adjustments" not in ctx.resume_inputs:
        yield RequestInput(
            interrupt_id="user_adjustments",
            message="Your study plan/materials have been generated! Would you like to make any adjustments, add topics, or generate a quiz for this plan?"
        )
        return

    feedback = ctx.resume_inputs["user_adjustments"]
    yield Event(
        output=feedback,
        state={"user_feedback": feedback, "feedback_completed": True}
    )


def final_output(ctx: Context, node_input: Any):
    if hasattr(node_input, "parts") and node_input.parts:
        text = node_input.parts[0].text
    else:
        text = str(node_input)

    yield Event(
        content=types.Content(role='model', parts=[types.Part.from_text(text=text)]),
        output=text
    )

# ==========================================
# 4. Workflow Definition
# ==========================================

root_agent = Workflow(
    name="study_coordinator_workflow",
    edges=[
        (START, security_checkpoint),
        (security_checkpoint, {"SECURITY_EVENT": security_violation_handler, "__DEFAULT__": study_orchestrator}),
        (study_orchestrator, hitl_decision_node),
        (hitl_decision_node, {"NEEDS_HITL": request_user_feedback, "SKIP_HITL": final_output}),
        (request_user_feedback, study_orchestrator)
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
