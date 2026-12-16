import operator
import os
from typing import  Any
from schemas import OnboardingState

def _try_llm_response(state: OnboardingState) -> str | None:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    deployment = os.getenv("AZURE_CHAT_DEPLOYMENT")
    api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")
    if not (endpoint and api_key and deployment):
        return None

    try:
        from langchain_openai import AzureChatOpenAI

        llm = AzureChatOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            azure_deployment=deployment,
            api_version=api_version,
            temperature=0.2,
            timeout=8,
        )
        docs = (state.get("documentation_result") or {}).get("required_documents", [])
        prompt = (
            "Eres el agente de respuesta de onboarding de un banco. Redacta un mensaje breve, cordial "
            "y claro (máximo 3 oraciones) en español para el cliente. Nunca reveles detalles internos "
            "de listas de riesgo ni scores técnicos.\n"
            f"- Cliente: {state['prospect_name']}\n"
            f"- Producto: {state['product']}\n"
            f"- Estado: {state['status']}\n"
            f"- Documentos requeridos: {docs}\n"
            f"- Código de caso (si aplica): {state.get('case_id')}\n"
            f"- Solución / siguientes pasos: {state.get('mitigation_plan')}"
        )
        return llm.invoke(prompt).content.strip()
    except Exception:
        return None


def response_agent(state: OnboardingState) -> dict[str, Any]:
    """Agente 4: Redacta la respuesta al cliente (sin permisos de tools externas)."""
    llm_msg = _try_llm_response(state)
    if llm_msg:
        return {
            "client_message": llm_msg,
            "audit_trail": ["response_agent: respuesta generada con Azure OpenAI"],
        }

    # Respaldo determinista (funciona 100% local sin API Key)
    name = state["prospect_name"]
    product = state["product"]
    if state["eligible"]:
        docs = (state.get("documentation_result") or {}).get("required_documents", [])
        extra = " con documentación adicional de respaldo" if state["status"] == "approved_with_conditions" else ""
        msg = (
            f"Hola {name}, tu solicitud para '{product}' fue preaprobada{extra}. "
            f"Para finalizar, adjunta los {len(docs)} documentos requeridos en el portal."
        )
    else:
        msg = (
            f"Hola {name}, tu solicitud para '{product}' requiere una validación adicional "
            f"(caso {state.get('case_id')}). Siguiente paso recomendado: {state.get('mitigation_plan')}"
        )

    return {
        "client_message": msg,
        "audit_trail": ["response_agent: respuesta generada con plantilla local"],
    }