from typing import  Any
from schemas import OnboardingState
from tools import invoke_authorized_tool

def documentation_agent(state: OnboardingState) -> dict[str, Any]:
    """Agente 3: Evalúa políticas del producto y prepara documentos con Tool 3."""
    try:
        risk_level = (state.get("risk_result") or {}).get("risk_level", "low")
        client_data = {
            "prospect_name": state["prospect_name"],
            "document_id": state["document_id"],
            "risk_level": risk_level,
        }
        res = invoke_authorized_tool(
            "documentation_agent",
            "prepare_documentation",
            product=state["product"],
            client_data=client_data,
        )
        final_status = "approved_with_conditions" if risk_level == "medium" else "approved"
        return {
            "documentation_result": res,
            "eligible": True,
            "status": final_status,
            "escalation_required": False,
            "audit_trail": [
                f"documentation_agent: OK ({len(res['required_documents'])} docs, {res['policy_applied']})"
            ],
        }
    except Exception as exc:
        return {
            "eligible": False,
            "status": "escalated",
            "escalation_required": True,
            "issue_type": "policy_or_doc_error",
            "issue_detail": str(exc),
            "audit_trail": [f"documentation_agent: ERROR -> {exc}"],
        }