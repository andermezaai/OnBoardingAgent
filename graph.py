import uuid
from typing import Any, Literal
from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph
from schemas import OnboardingState
from documentation_agent import documentation_agent
from identity_agent import identity_agent
from response_agent import response_agent
from risk_agent import risk_agent

load_dotenv(override=True)

def mitigation_node(state: OnboardingState) -> dict[str, Any]:
    """Mitiga incertidumbre, ambigüedad o fallos proponiendo una solución concreta."""
    case_id = f"KYC-{uuid.uuid4().hex[:8].upper()}"
    issue = state.get("issue_type")

    solutions = {
        "low_confidence": (
            "Solicitar al cliente una nueva captura nítida del documento y prueba de vida (video-KYC), "
            "derivando el expediente a un analista para validación manual."
        ),
        "identity_unverified": (
            "Invitar al cliente a validar su documento de identidad original de forma presencial en "
            "agencia o mediante canal asistido de verificación."
        ),
        "high_risk": (
            "Escalar silenciosamente el caso al Oficial de Cumplimiento (AML/KYC) para debida diligencia "
            "reforzada dentro de 24-48h hábiles, sin revelar alertas internas de listas al cliente."
        ),
        "policy_risk_mismatch": (
            "Ofrecer un producto alternativo acorde a política (ej. Cuenta de Ahorros con documentación "
            "de respaldo) o derivar a evaluación de riesgo asistida."
        ),
        "tool_failure": (
            "Activar reintento asíncrono del servicio externo caído y notificar al cliente para retomar "
            "su solicitud con su código de caso sin perder sus datos."
        ),
        "policy_or_doc_error": (
            "Confirmar con el cliente un producto válido del catálogo (cuenta_ahorros, cuenta_corriente, "
            "tarjeta_credito) o derivar a un asesor comercial."
        ),
    }
    plan = solutions.get(issue, "Escalar el caso a revisión manual de un especialista de onboarding.")

    return {
        "case_id": case_id,
        "mitigation_plan": plan,
        "audit_trail": [f"mitigation_node: caso {case_id} creado por '{issue}'"],
    }

#ARISTAS CONDICIONALES DEL ORQUESTADOR
def route_after_identity(state: OnboardingState) -> Literal["risk_agent", "mitigation_node"]:
    return "mitigation_node" if state.get("escalation_required") else "risk_agent"


def route_after_risk(state: OnboardingState) -> Literal["documentation_agent", "mitigation_node"]:
    return "mitigation_node" if state.get("escalation_required") else "documentation_agent"


def route_after_documentation(state: OnboardingState) -> Literal["response_agent", "mitigation_node"]:
    return "mitigation_node" if state.get("escalation_required") else "response_agent"


# 4. COMPILACIÓN DEL GRAFO
def build_onboarding_graph():
    builder = StateGraph(OnboardingState)

    builder.add_node("identity_agent", identity_agent)
    builder.add_node("risk_agent", risk_agent)
    builder.add_node("documentation_agent", documentation_agent)
    builder.add_node("mitigation_node", mitigation_node)
    builder.add_node("response_agent", response_agent)

    builder.add_edge(START, "identity_agent")
    builder.add_conditional_edges("identity_agent", route_after_identity)
    builder.add_conditional_edges("risk_agent", route_after_risk)
    builder.add_conditional_edges("documentation_agent", route_after_documentation)
    builder.add_edge("mitigation_node", "response_agent")
    builder.add_edge("response_agent", END)

    return builder.compile()


onboarding_graph = build_onboarding_graph()