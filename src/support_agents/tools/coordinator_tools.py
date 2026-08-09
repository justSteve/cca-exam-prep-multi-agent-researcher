"""Coordinator tool handlers for reactive support routing.

These are the coordinator's own tools — they don't delegate to subagents,
they help the coordinator DECIDE what to do next. The actual delegation
happens via the agent loop, not through these handlers.

Key contrast with Research: Research's coordinator tools execute batch
operations (collect_results, compile_report). Support's coordinator tools
support per-turn decision-making (assess_situation, update_case_facts).
"""

from __future__ import annotations

import json

from support_agents.services.container import ServiceContainer


def handle_assess_situation(input_dict: dict, services: ServiceContainer) -> str:
    """Assess current case state and recommend next action."""
    case_facts = input_dict.get("case_facts", {})
    customer_message = input_dict.get("customer_message", "")

    recommendations = []

    # Step 1: Customer verification is always first
    if not case_facts.get("customer_verified"):
        return json.dumps({
            "status": "success",
            "recommended_action": "verify_customer",
            "agent": "triage",
            "reason": "Customer must be verified before any other action",
            "priority": "required",
        })

    # Step 2: Issue classification
    if not case_facts.get("issue_category"):
        return json.dumps({
            "status": "success",
            "recommended_action": "classify_issue",
            "agent": "triage",
            "reason": "Issue not yet classified — need category for routing",
            "priority": "required",
        })

    # Step 3: Route based on category and state
    category = case_facts.get("issue_category")
    policy_checked = case_facts.get("policy_checked", False)
    escalated = case_facts.get("escalated", False)

    if escalated:
        return json.dumps({
            "status": "success",
            "recommended_action": "finalize_escalation",
            "agent": "escalation",
            "reason": "Case already escalated — finalize with supervisor",
            "priority": "high",
        })

    if category in ("billing", "returns"):
        if not policy_checked:
            recommendations.append({
                "action": "check_eligibility",
                "agent": "billing",
                "reason": "Return eligibility not yet checked",
            })
        elif case_facts.get("policy_eligible"):
            recommendations.append({
                "action": "process_refund",
                "agent": "billing",
                "reason": "Customer eligible — process refund",
            })
        else:
            # Not eligible — consider escalation for VIP
            tier = case_facts.get("customer_tier")
            if tier in ("gold", "silver"):
                recommendations.append({
                    "action": "retention_review",
                    "agent": "escalation",
                    "reason": f"{tier} customer outside policy — review for exception",
                })
            else:
                recommendations.append({
                    "action": "inform_customer",
                    "agent": "coordinator",
                    "reason": "Not eligible per policy, no exception path",
                })

    elif category == "shipping":
        recommendations.append({
            "action": "track_and_investigate",
            "agent": "shipping",
            "reason": "Shipping issue — check carrier status",
        })

    else:
        recommendations.append({
            "action": "general_inquiry",
            "agent": "triage",
            "reason": "General inquiry — gather more information",
        })

    if recommendations:
        rec = recommendations[0]
        return json.dumps({"status": "success", **rec, "priority": "normal"})

    return json.dumps({
        "status": "success",
        "recommended_action": "resolve_case",
        "agent": "coordinator",
        "reason": "All actions complete — ready to close",
        "priority": "normal",
    })


def handle_delegate_to_agent(input_dict: dict, services: ServiceContainer) -> str:
    """Record a delegation decision. The actual agent loop runs separately."""
    agent_type = input_dict.get("agent_type", "")
    instruction = input_dict.get("instruction", "")
    context = input_dict.get("context", "")

    if not agent_type or not instruction:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "delegate_to_agent",
            "message": "agent_type and instruction are required",
            "retry_eligible": False,
        })

    valid_agents = {"triage", "billing", "shipping", "escalation"}
    if agent_type not in valid_agents:
        return json.dumps({
            "status": "error",
            "error_type": "invalid_agent",
            "category": "validation",
            "source": "delegate_to_agent",
            "message": f"Unknown agent_type: {agent_type}. Valid: {', '.join(sorted(valid_agents))}",
            "retry_eligible": False,
        })

    return json.dumps({
        "status": "success",
        "delegated_to": agent_type,
        "instruction": instruction,
        "context_length": len(context),
        "context_preview": context[:200] if context else "",
    })


def handle_update_case_facts(input_dict: dict, services: ServiceContainer) -> str:
    """Accept fact updates. Validation only — the caller merges into CaseFacts."""
    updates = input_dict.get("updates", {})

    if not updates:
        return json.dumps({
            "status": "error",
            "error_type": "no_updates",
            "category": "validation",
            "source": "update_case_facts",
            "message": "No updates provided",
            "retry_eligible": False,
        })

    valid_fields = {
        "customer_verified", "customer_id", "customer_tier",
        "order_found", "order_id", "order_status",
        "issue_category", "policy_checked", "policy_eligible",
        "refund_processed", "escalated", "escalation_reason",
    }

    accepted = {}
    rejected = []
    for key, value in updates.items():
        if key in valid_fields:
            accepted[key] = value
        else:
            rejected.append(key)

    return json.dumps({
        "status": "success",
        "accepted": accepted,
        "rejected": rejected,
    })


def handle_resolve_case(input_dict: dict, services: ServiceContainer) -> str:
    resolution_type = input_dict.get("resolution_type", "")
    summary = input_dict.get("summary", "")

    if not resolution_type:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "resolve_case",
            "message": "resolution_type is required",
            "retry_eligible": False,
        })

    valid_types = {"resolved", "escalated", "pending_customer", "no_action"}
    if resolution_type not in valid_types:
        return json.dumps({
            "status": "error",
            "error_type": "invalid_resolution",
            "category": "validation",
            "source": "resolve_case",
            "message": f"Invalid resolution_type. Valid: {', '.join(sorted(valid_types))}",
            "retry_eligible": False,
        })

    return json.dumps({
        "status": "success",
        "resolution_type": resolution_type,
        "summary": summary,
        "finalized": True,
    })
