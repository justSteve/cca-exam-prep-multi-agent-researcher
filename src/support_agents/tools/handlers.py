"""Dispatch registry for support tool handlers.

Same pattern as Research: keyed by (agent_type, tool_name) for per-agent
isolation. A billing agent cannot call triage tools and vice versa.
"""

from __future__ import annotations

import json
from collections.abc import Callable

from support_agents.services.container import ServiceContainer
from support_agents.tools.billing_tools import (
    handle_apply_credit,
    handle_check_return_eligibility,
    handle_get_invoice,
    handle_process_refund,
)
from support_agents.tools.coordinator_tools import (
    handle_assess_situation,
    handle_delegate_to_agent,
    handle_resolve_case,
    handle_update_case_facts,
)
from support_agents.tools.escalation_tools import (
    handle_apply_exception,
    handle_create_retention_offer,
    handle_escalate_to_human,
    handle_review_case_history,
)
from support_agents.tools.shipping_tools import (
    handle_check_carrier_status,
    handle_file_delivery_complaint,
    handle_track_order,
    handle_update_address,
)
from support_agents.tools.triage_tools import (
    handle_check_account_status,
    handle_classify_issue,
    handle_create_ticket,
    handle_lookup_customer,
)

Handler = Callable[[dict, ServiceContainer], str]

DISPATCH: dict[str, dict[str, Handler]] = {
    "triage": {
        "lookup_customer": handle_lookup_customer,
        "classify_issue": handle_classify_issue,
        "check_account_status": handle_check_account_status,
        "create_ticket": handle_create_ticket,
    },
    "billing": {
        "get_invoice": handle_get_invoice,
        "process_refund": handle_process_refund,
        "check_return_eligibility": handle_check_return_eligibility,
        "apply_credit": handle_apply_credit,
    },
    "shipping": {
        "track_order": handle_track_order,
        "update_address": handle_update_address,
        "file_delivery_complaint": handle_file_delivery_complaint,
        "check_carrier_status": handle_check_carrier_status,
    },
    "escalation": {
        "review_case_history": handle_review_case_history,
        "apply_exception": handle_apply_exception,
        "create_retention_offer": handle_create_retention_offer,
        "escalate_to_human": handle_escalate_to_human,
    },
    "coordinator": {
        "assess_situation": handle_assess_situation,
        "delegate_to_agent": handle_delegate_to_agent,
        "update_case_facts": handle_update_case_facts,
        "resolve_case": handle_resolve_case,
    },
}


def dispatch(agent_type: str, tool_name: str, input_dict: dict, services: ServiceContainer) -> str:
    """Route a tool call to the correct handler.

    Returns a JSON string — always. On dispatch errors, returns a structured
    error response (never raises).
    """
    agent_handlers = DISPATCH.get(agent_type)
    if agent_handlers is None:
        return json.dumps({
            "status": "error",
            "error_type": "invalid_input",
            "category": "validation",
            "source": "dispatch",
            "message": f"Unknown agent_type: {agent_type}",
            "retry_eligible": False,
            "fallback_action": None,
        })
    handler = agent_handlers.get(tool_name)
    if handler is None:
        return json.dumps({
            "status": "error",
            "error_type": "invalid_input",
            "category": "validation",
            "source": "dispatch",
            "message": f"Unknown tool '{tool_name}' for agent '{agent_type}'",
            "retry_eligible": False,
            "fallback_action": None,
        })
    return handler(input_dict, services)
