from typing import Any, Callable

# Políticas simuladas del banco por producto
BANK_POLICIES: dict[str, dict[str, Any]] = {
    "cuenta_ahorros": {
        "min_identity_confidence": 0.8,
        "allowed_risk_levels": ["low", "medium"],
        "base_documents": [
            "Cédula de identidad vigente",
            "Planilla de servicio básico",
            "Contrato de apertura de Cuenta de Ahorros",
        ],
        "medium_risk_extra_docs": [
            "Declaración de origen lícito de fondos",
            "Comprobante de ingresos o rol de pagos",
        ],
    },
    "cuenta_corriente": {
        "min_identity_confidence": 0.8,
        "allowed_risk_levels": ["low"],
        "base_documents": [
            "Cédula de identidad vigente",
            "Certificado de ingresos o RUC activo",
            "Referencias bancarias o personales",
            "Contrato de Cuenta Corriente",
        ],
        "medium_risk_extra_docs": [],
    },
    "tarjeta_credito": {
        "min_identity_confidence": 0.85,
        "allowed_risk_levels": ["low"],
        "base_documents": [
            "Cédula de identidad vigente",
            "Últimos 3 roles de pago o declaración de impuestos",
            "Autorización de consulta de buró de crédito",
        ],
        "medium_risk_extra_docs": [],
    },
}



# TOOL 1 verify_identity

def verify_identity(document_id: str) -> dict[str, Any]:
    """Valida identidad del prospecto. Si confidence < 0.8 requiere escalamiento."""
    if document_id == "1700000001":
        return {"verified": True, "confidence": 0.65}  # Ambiguo / baja confianza (< 0.8)
    if document_id == "1700000000":
        return {"verified": False, "confidence": 0.25}  # Identidad no verificada
    return {"verified": True, "confidence": 0.95}  # Caso normal aprobado


# TOOL 2 check_risk_lists
def check_risk_lists(name: str, document_id: str) -> dict[str, Any]:
    """Consulta listas de riesgo/cumplimiento. Si risk_level == 'high' requiere escalamiento."""
    if document_id == "1700000002" or "riesgo" in name.lower():
        return {"risk_level": "high", "matches": ["LISTA_OFAC_COINCIDENCIA", "PEP_ALERT"]}
    if document_id == "1700000003":
        return {"risk_level": "medium", "matches": ["HOMONIMO_PARCIAL"]}
    return {"risk_level": "low", "matches": []}

# TOOL 3 (Mock): prepare_documentation(product, client_data)
def prepare_documentation(product: str, client_data: dict[str, Any]) -> dict[str, Any]:
    """Prepara la lista de documentos requeridos según producto y políticas del banco."""
    policy = BANK_POLICIES.get(product.lower())
    if not policy:
        raise ValueError(f"Producto '{product}' no soportado por las políticas del banco.")

    docs = list(policy["base_documents"])
    risk_level = client_data.get("risk_level", "low")
    if risk_level == "medium" and policy["medium_risk_extra_docs"]:
        docs.extend(policy["medium_risk_extra_docs"])

    return {
        "product": product.lower(),
        "required_documents": docs,
        "policy_applied": f"POL-{product.upper()}-2026",
    }



# CONTROL DE PERMISOS DEL ORQUESTADOR
TOOL_REGISTRY: dict[str, Callable[..., dict[str, Any]]] = {
    "verify_identity": verify_identity,
    "check_risk_lists": check_risk_lists,
    "prepare_documentation": prepare_documentation,
}

AGENT_TOOL_ALLOWLIST: dict[str, set[str]] = {
    "identity_agent": {"verify_identity"},
    "risk_agent": {"check_risk_lists"},
    "documentation_agent": {"prepare_documentation"},
    "response_agent": set(),  # Sin acceso a herramientas externas
}


def invoke_authorized_tool(agent_name: str, tool_name: str, **kwargs: Any) -> dict[str, Any]:
    """El orquestador valida que el agente tenga permiso antes de ejecutar la tool."""
    allowed = AGENT_TOOL_ALLOWLIST.get(agent_name, set())
    if tool_name not in allowed:
        raise PermissionError(
            f"Acceso denegado: '{agent_name}' no tiene permiso para usar '{tool_name}'."
        )
    return TOOL_REGISTRY[tool_name](**kwargs)