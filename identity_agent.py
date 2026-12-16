from typing import  Any
from schemas import OnboardingState
from tools import BANK_POLICIES, invoke_authorized_tool

def identity_agent(state: OnboardingState) -> dict[str, Any]:
    """Agente 1: Verifica identidad usando exclusivamente Tool 1."""
    try:
        res = invoke_authorized_tool(
            "identity_agent",
            "verify_identity",
            document_id=state["document_id"],
        )
        policy = BANK_POLICIES.get(state["product"].lower(), {})
        min_conf = policy.get("min_identity_confidence", 0.8)

        if not res["verified"]:
            return {
                "identity_result": res,
                "eligible": False,
                "status": "rejected",
                "escalation_required": True,
                "issue_type": "identity_unverified",
                "issue_detail": f"Identidad no verificada (confidence={res['confidence']}).",
                "audit_trail": [f"identity_agent: verified=False, confidence={res['confidence']}"],
            }

        if res["confidence"] < min_conf:
            return {
                "identity_result": res,
                "eligible": False,
                "status": "escalated",
                "escalation_required": True,
                "issue_type": "low_confidence",
                "issue_detail": f"Confianza de identidad {res['confidence']} < umbral {min_conf}.",
                "audit_trail": [f"identity_agent: confianza baja ({res['confidence']} < {min_conf}) -> escalar"],
            }

        return {
            "identity_result": res,
            "audit_trail": [f"identity_agent: OK (verified=True, confidence={res['confidence']})"],
        }
    except Exception as exc:
        return {
            "eligible": False,
            "status": "escalated",
            "escalation_required": True,
            "issue_type": "tool_failure",
            "issue_detail": f"Fallo en verificación de identidad: {exc}",
            "audit_trail": [f"identity_agent: ERROR -> {exc}"],
        }