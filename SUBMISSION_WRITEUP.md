# NutriHeal AI — Submission Write-Up

## Problem Statement

Post-surgery patients face a critical but often overlooked challenge: knowing exactly what to eat during recovery. Generic dietary advice fails to account for the specific nutrients depleted or demanded by different surgical procedures. A patient recovering from cardiac bypass surgery has fundamentally different nutritional needs than one recovering from gastric bypass or appendectomy.

Nurses and dietitians are often stretched thin, and patients are discharged with vague guidance. NutriHeal AI addresses this gap by providing surgery-specific, allergy-aware, human-reviewed dietary recommendations — instantly and intelligently.

---

## Solution Architecture

```
Patient Input (JSON: surgery_type, allergies, dislikes)
        │
        ▼
┌─────────────────────┐
│  security_checkpoint │  ← PII scrub + injection detect + medication filter
└─────────┬───────────┘
          │
    ┌─────┴────────────────┐
SECURITY_EVENT           safe
    │                      │
    ▼                      ▼
decline_node       clinical_coordinator (orchestrator LlmAgent)
                          │
              ┌───────────┴──────────────┐
              ▼                          ▼
     dietary_analyst           allergy_substitute_agent
       (LlmAgent)                   (LlmAgent)
       [MCP tools]                  [MCP tools]
              │
              ▼
    human_approval_checkpoint  ← RequestInput (HITL pause)
              │
      ┌───────┴──────────┐
   feedback           approved
      │                   │
      ▼                   ▼
 clinical_coordinator  finalize_diet_plan
 (re-runs with feedback)   (final output)

MCP Server ──────────────► dietary_analyst + allergy_substitute_agent
```

---

## Concepts Used

| Concept | File | Description |
|---------|------|-------------|
| **ADK Workflow** | `app/agent.py` | Graph-based pipeline with `Workflow`, `START`, routed edges |
| **LlmAgent** | `app/agent.py` | `clinical_coordinator`, `dietary_analyst`, `allergy_substitute_agent` |
| **AgentTool** | `app/agent.py` L125 | Coordinator delegates to sub-agents via `AgentTool` |
| **ctx.state** | `app/agent.py` L212-215 | Passes `surgery_type`, `allergies`, `dislikes`, `feedback` between nodes |
| **RequestInput (HITL)** | `app/agent.py` L243 | Human approval gate before finalizing diet plan |
| **MCP Server** | `app/mcp_server.py` | Stdio transport, 5 nutritional tools |
| **MCPToolset** | `app/agent.py` L70 | Wired into `dietary_analyst` + `allergy_substitute_agent` |
| **Security Checkpoint** | `app/agent.py` L129 | Function node: PII, injection, medications |
| **Agents CLI** | `Makefile` | `make playground` launches via `agents-cli playground` |

---

## Security Design

| Control | Implementation | Why It Matters |
|---------|---------------|----------------|
| **PII Scrubbing** | Regex redaction of phone numbers + emails from all input fields | Patients may include personal contact info in freeform fields; must not reach LLM |
| **Prompt Injection Detection** | Keyword list: `ignore instructions`, `jailbreak`, `system override`, `you are now` | Prevents adversarial hijacking of the clinical AI |
| **Medication Filter** | Keyword list: opioids, benzodiazepines, stimulants (oxycodone, fentanyl, xanax, etc.) | Dietary advisor must not prescribe medications — legal and safety boundary |
| **Structured Audit Log** | JSON log on every request with `severity: INFO/WARNING/CRITICAL` | Full traceability for clinical governance and compliance |

---

## MCP Server Design

| Tool | Purpose |
|------|---------|
| `get_nutritional_profile` | Returns macro/micronutrient profile for a surgery type |
| `get_recommended_foods` | Returns food list by surgery type and food category |
| `get_allergen_alternatives` | Suggests safe swaps for allergen-containing foods |
| `get_top_foods_for_nutrients` | Finds foods richest in a specified nutrient |
| `get_recovery_timeline` | Returns phase-based dietary guidance for recovery duration |

Both `dietary_analyst` and `allergy_substitute_agent` are connected to the MCP server via `McpToolset` with stdio transport.

---

## HITL Flow

**Where:** After `clinical_coordinator` generates the initial diet plan, `human_approval_checkpoint` pauses execution and presents the plan to a clinician or caregiver via `RequestInput`.

**Why:** Post-surgery dietary recommendations carry clinical risk. A human must review and approve before the plan is finalized and delivered to the patient.

**Two paths:**
- `approve` → `finalize_diet_plan` (plan delivered)
- Any other text → treated as feedback, looped back to `clinical_coordinator` for revision

---

## Demo Walkthrough

1. **Test 1 (Normal):** CABG patient, peanut allergy → Security passes → Coordinator orchestrates dietary analysis + allergy substitution → Human approval prompt → Approved → Finalized heart-healthy, peanut-free plan.

2. **Test 2 (Injection):** Malicious input with `ignore previous instructions` → Security checkpoint detects injection keyword → Routed to `decline_node` → User sees `⚠️ Security Alert` message. Plan is never generated.

3. **Test 3 (Medication):** Patient attempts to ask for oxycodone via the allergies field → Medication filter triggers → Decline node responds with out-of-scope advisory.

---

## Impact / Value Statement

- **Patients** receive surgery-specific, personalized nutrition guidance within seconds instead of waiting hours for a dietitian.
- **Clinicians** maintain oversight via the Human-in-the-Loop approval gate — AI suggests, humans approve.
- **Hospitals** benefit from a consistent, auditable, compliant dietary workflow with zero PII leakage risk.
- **Caregivers and families** can query the system on behalf of patients and receive actionable, safe meal plans immediately.

NutriHeal AI demonstrates how responsible, secure, multi-agent AI can directly improve patient outcomes in the healthcare domain.
