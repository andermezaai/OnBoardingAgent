from typing import  Any
from schemas import OnboardingState
from tools import BANK_POLICIES, invoke_authorized_tool



def risk_agent(state: OnboardingState) -> dict[str, Any]:
    """Agente 2: Consulta listas de riesgo usando exclusivamente Tool 2."""
    try:
        res = invoke_authorized_tool(
            "risk_agent",
            "check_risk_lists",
            name=state["prospect_name"],
            document_id=state["document_id"],
        )
        risk_level = res["risk_level"]
        policy = BANK_POLICIES.get(state["product"].lower())

        if risk_level == "high":
            return {
                "risk_result": res,
                "eligible": False,
                "status": "escalated",
                "escalation_required": True,
                "issue_type": "high_risk",
                "issue_detail": "Riesgo alto detectado en listas de control.",
                "audit_trail": [f"risk_agent: risk_level=high ({len(res['matches'])} coincidencias) -> escalar"],
            }

        if policy and risk_level not in policy["allowed_risk_levels"]:
            return {
                "risk_result": res,
                "eligible": False,
                "status": "escalated",
                "escalation_required": True,
                "issue_type": "policy_risk_mismatch",
                "issue_detail": f"El producto '{state['product']}' no admite nivel de riesgo '{risk_level}'.",
                "audit_trail": [f"risk_agent: risk_level={risk_level} no permitido para {state['product']}"],
            }

        return {
            "risk_result": res,
            "audit_trail": [f"risk_agent: OK (risk_level={risk_level})"],
        }
    except Exception as exc:
        return {
            "eligible": False,
            "status": "escalated",
            "escalation_required": True,
            "issue_type": "tool_failure",
            "issue_detail": f"Fallo en consulta de listas de riesgo: {exc}",
            "audit_trail": [f"risk_agent: ERROR -> {exc}"],
        }