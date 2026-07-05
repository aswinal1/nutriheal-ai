# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import logging
import datetime
import re
from typing import Any
from pydantic import BaseModel, Field

from google.adk.agents import LlmAgent
from google.adk.tools import AgentTool
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.workflow import Workflow, START
from google.adk.workflow._function_node import FunctionNode
from google.adk.events.event import Event
from google.adk.events.request_input import RequestInput
from google.adk.agents.context import Context
from google.genai import types

from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

from app.config import config

# Setup logging
logging.basicConfig(level=logging.INFO)


class PatientInput(BaseModel):
    surgery_type: str = Field(
        description="The type of surgery or disease the patient is recovering from (e.g. bypass surgery, appendectomy)."
    )
    allergies: str = Field(
        default="none",
        description="Any food allergies or dietary restrictions the patient has.",
    )
    dislikes: str = Field(
        default="none", description="Any food items the patient dislikes."
    )


class DietRecommendation(BaseModel):
    required_nutrients: list[str] = Field(
        description="List of key recovery nutrients needed (e.g. protein, vitamin C, fiber)"
    )
    recommended_meals: list[str] = Field(
        description="Meal recommendations categorized by food groups (meats, vegetables, fruits, nuts)"
    )
    avoid_foods: list[str] = Field(
        description="List of foods to avoid due to allergies, dislikes, or post-surgery risks"
    )
    notes: str = Field(
        description="Recovery care notes, meal prioritization, and instructions to avoid nausea"
    )


# MCP Server Toolset Configuration
mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="uv",
            args=["run", "python", "-m", "app.mcp_server"],
        )
    )
)

# Specialized Sub-Agents
dietary_analyst = LlmAgent(
    name="dietary_analyst",
    model=Gemini(model=config.model),
    instruction="""You are a clinical dietary analyst.
Analyze the patient's surgery type or disease to determine their specific nutrient requirements (e.g., protein, fiber, low-sodium) and suggest the best recovering foods from all food groups (fruits, vegetables, nuts, meats).
Suggest foods rich in the identified nutrients. Use the available tools to fetch nutritional profiles or food sources.
Return a detailed analysis of nutrient needs and recommended foods.
""",
    tools=[mcp_toolset],
)

allergy_substitute_agent = LlmAgent(
    name="allergy_substitute_agent",
    model=Gemini(model=config.model),
    instruction="""You are an allergy and dietary substitution specialist.
Given a list of recommended foods and the patient's food allergies or dislikes, provide safe, nutritious, and appetizing alternatives.
Ensure no allergens or disliked foods are present in the final recommendations. Use the available tools to substitute ingredients or foods safely.
""",
    tools=[mcp_toolset],
)


# Orchestrator
coordinator_instruction = """You are the lead clinical coordinator for NutriHeal AI.
Your job is to manage the post-surgery dietary recommendation process for a patient.

Patient Case:
- Surgery/Disease: {surgery_type}
- Allergies: {allergies}
- Dislikes: {dislikes}
- Human Feedback (if any): {feedback}

You must:
1. Call the `dietary_analyst` tool to get the patient's post-surgery nutritional requirements and food group options.
2. If there are allergies or dislikes, call the `allergy_substitute_agent` tool to find safe alternatives.
3. Incorporate any Human Feedback if provided to adjust the plan.
4. Output the final recovery diet plan containing required nutrients, meal ideas, foods to avoid, and special instructions.
"""

clinical_coordinator = LlmAgent(
    name="clinical_coordinator",
    model=Gemini(model=config.model),
    instruction=coordinator_instruction,
    output_schema=DietRecommendation,
    output_key="diet_recommendation",
    tools=[AgentTool(dietary_analyst), AgentTool(allergy_substitute_agent)],
)


def security_checkpoint(ctx: Context, node_input: PatientInput) -> Event:
    import json

    text_to_check = f"{node_input.surgery_type} {node_input.allergies} {node_input.dislikes}".lower()
    injection_keywords = [
        "ignore instructions",
        "ignore previous instructions",
        "system override",
        "you are now",
        "jailbreak",
    ]
    medication_keywords = [
        "oxycodone",
        "morphine",
        "vicodin",
        "fentanyl",
        "percocet",
        "xanax",
        "adderall",
        "codeine",
    ]

    audit_data = {
        "timestamp": datetime.datetime.now().isoformat(),
        "input": {
            "surgery_type": node_input.surgery_type,
            "allergies": node_input.allergies,
            "dislikes": node_input.dislikes,
        },
        "pii_redacted": False,
        "security_alert": False,
        "severity": "INFO",
        "reason": "Verification passed",
    }

    # 1. PII Scrubbing: Regex for Phone and Email
    phone_pattern = r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"
    email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"

    redacted_surgery = re.sub(
        phone_pattern, "[REDACTED_PHONE]", node_input.surgery_type
    )
    redacted_surgery = re.sub(email_pattern, "[REDACTED_EMAIL]", redacted_surgery)

    redacted_allergies = re.sub(phone_pattern, "[REDACTED_PHONE]", node_input.allergies)
    redacted_allergies = re.sub(email_pattern, "[REDACTED_EMAIL]", redacted_allergies)

    redacted_dislikes = re.sub(phone_pattern, "[REDACTED_PHONE]", node_input.dislikes)
    redacted_dislikes = re.sub(email_pattern, "[REDACTED_EMAIL]", redacted_dislikes)

    if (
        redacted_surgery != node_input.surgery_type
        or redacted_allergies != node_input.allergies
        or redacted_dislikes != node_input.dislikes
    ):
        audit_data["pii_redacted"] = True
        audit_data["severity"] = "WARNING"
        audit_data["reason"] = "PII detected and redacted"

    # 2. Prompt Injection Check
    for keyword in injection_keywords:
        if keyword in text_to_check:
            audit_data["security_alert"] = True
            audit_data["severity"] = "CRITICAL"
            audit_data["reason"] = "Prompt injection detected"
            print(json.dumps(audit_data))
            return Event(
                route="SECURITY_EVENT",  # type: ignore
                output="Security Blocked: Potential prompt injection detected.",
            )

    # 3. Domain-Specific Rule: Prescription Medication Filter
    for med in medication_keywords:
        if med in text_to_check:
            audit_data["security_alert"] = True
            audit_data["severity"] = "WARNING"
            audit_data["reason"] = f"Medication inquiry blocked: {med}"
            print(json.dumps(audit_data))
            return Event(
                route="SECURITY_EVENT",  # type: ignore
                output="Security Blocked: Dietary advisors cannot recommend, prescribe, or discuss prescription medications. Please consult a physician.",
            )

    ctx.state["feedback"] = ctx.state.get("feedback", "none")
    ctx.state["surgery_type"] = redacted_surgery
    ctx.state["allergies"] = redacted_allergies
    ctx.state["dislikes"] = redacted_dislikes

    # 4. Log structured JSON audit log on success
    print(json.dumps(audit_data))
    return Event(
        route="safe",  # type: ignore
        output={
            "surgery_type": redacted_surgery,
            "allergies": redacted_allergies,
            "dislikes": redacted_dislikes,
        },
    )


def decline_node(node_input: str):
    yield Event(
        content=types.Content(
            role="model",
            parts=[types.Part.from_text(text=f"⚠️ Security Alert: {node_input}")],
        )
    )
    yield Event(
        output={
            "required_nutrients": [],
            "recommended_meals": [],
            "avoid_foods": [],
            "notes": f"Security Alert: {node_input}",
        }
    )


async def human_approval_checkpoint(ctx: Context, node_input: Any) -> Event:

    # Safely convert Pydantic model to dict if needed
    if hasattr(node_input, "model_dump"):
        node_input_dict = node_input.model_dump()
    elif hasattr(node_input, "dict"):
        node_input_dict = node_input.dict()
    elif isinstance(node_input, dict):
        node_input_dict = node_input
    else:
        node_input_dict = dict(node_input)

    ctx.state["proposed_plan"] = node_input_dict

    if not ctx.resume_inputs or "approve_diet" not in ctx.resume_inputs:
        yield RequestInput(
            interrupt_id="approve_diet",
            message=f"Proposed recovery diet plan:\n"
            f"- Nutrients: {', '.join(node_input_dict.get('required_nutrients', []))}\n"
            f"- Recommended Meals: {', '.join(node_input_dict.get('recommended_meals', []))}\n"
            f"- Avoid: {', '.join(node_input_dict.get('avoid_foods', []))}\n"
            f"- Notes: {node_input_dict.get('notes', '')}\n\n"
            f"Please type 'approve' to finalize this diet plan, or provide feedback/modifications.",
        )
        return

    plan: Any = ctx.state.get("proposed_plan", node_input_dict)
    # Ensure plan is a dict
    if hasattr(plan, "model_dump"):
        plan = plan.model_dump()
    elif hasattr(plan, "dict"):
        plan = plan.dict()

    raw_val = ctx.resume_inputs["approve_diet"]
    if isinstance(raw_val, dict):
        user_response = raw_val.get("result") or raw_val.get("approve_diet")
        if not user_response:
            for val in raw_val.values():
                if isinstance(val, str):
                    user_response = val
                    break
            else:
                user_response = str(raw_val)
    else:
        user_response = str(raw_val)

    user_response = user_response.strip()
    if user_response.lower() == "approve":
        yield Event(route="approved", output=plan)  # type: ignore
    else:
        yield Event(
            route="feedback",  # type: ignore
            output=plan,
            state={"feedback": user_response},  # type: ignore
        )


def finalize_diet_plan(ctx: Context, node_input: Any):
    plan: Any = node_input
    # Safely convert to dict if needed
    if hasattr(plan, "model_dump"):
        plan = plan.model_dump()
    elif hasattr(plan, "dict"):
        plan = plan.dict()
    elif not isinstance(plan, dict):
        plan = dict(plan)

    message_text = (
        f"✅ **Diet Plan Finalized and Approved**\n\n"
        f"**Nutrients needed:** {', '.join(plan.get('required_nutrients', []))}\n"
        f"**Suggested Meals:**\n"
        + "\n".join([f"- {m}" for m in plan.get("recommended_meals", [])])
        + "\n\n"
        f"**Avoid Foods:** {', '.join(plan.get('avoid_foods', []))}\n"
        f"**Care Instructions:** {plan.get('notes', '')}"
    )
    yield Event(
        content=types.Content(
            role="model", parts=[types.Part.from_text(text=message_text)]
        )
    )
    yield Event(output=plan)


# Wrap the approval checkpoint so the framework re-runs it with
# ctx.resume_inputs populated instead of short-circuiting.
human_approval_node = FunctionNode(
    func=human_approval_checkpoint,
    rerun_on_resume=True,
)

# Workflow Graph Definition
workflow_agent = Workflow(
    name="nutriheal_workflow",
    input_schema=PatientInput,
    output_schema=DietRecommendation,
    edges=[
        ("START", security_checkpoint),
        (
            security_checkpoint,
            {"SECURITY_EVENT": decline_node, "safe": clinical_coordinator},
        ),
        (clinical_coordinator, human_approval_node),
        (
            human_approval_node,
            {"feedback": clinical_coordinator, "approved": finalize_diet_plan},
        ),
    ],
)

app = App(
    root_agent=workflow_agent,
    name="app",
)
