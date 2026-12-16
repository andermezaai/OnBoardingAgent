import logging
import time
import uuid

from fastapi import FastAPI, Header

from graph import onboarding_graph
from schemas import OnboardingRequest, OnboardingResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("onboarding_api")

app = FastAPI(title="Onboarding Digital Multi-Agente", version="1.0.0")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/v1/onboarding/start", response_model=OnboardingResponse)
async def start_onboarding(
    payload: OnboardingRequest,
    x_request_id: str | None = Header(default=None),
):
    request_id = x_request_id or str(uuid.uuid4())
    start_time = time.perf_counter()

    initial_state = {
        "request_id": request_id,
        "prospect_name": payload.prospect_name,
        "document_id": payload.document_id,
        "product": payload.product,
        "identity_result": None,
        "risk_result": None,
        "documentation_result": None,
        "eligible": False,
        "status": "escalated",
        "escalation_required": False,
        "issue_type": None,
        "issue_detail": None,
        "case_id": None,
        "mitigation_plan": None,
        "client_message": "",
        "audit_trail": [f"orchestrator: inicio onboarding request_id={request_id}"],
    }

    final_state = onboarding_graph.invoke(initial_state, config={"recursion_limit": 10})
    latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
    logger.info("request_id=%s status=%s latency_ms=%s", request_id, final_state["status"], latency_ms)

    docs = (final_state.get("documentation_result") or {}).get("required_documents", [])

    return OnboardingResponse(
        request_id=request_id,
        session_id=f"sess-{request_id[:8]}",
        status=final_state["status"],
        eligible=final_state["eligible"],
        prospect_name=payload.prospect_name,
        document_id=payload.document_id,
        product=payload.product,
        client_message=final_state["client_message"],
        required_documents=docs,
        escalation_required=final_state["escalation_required"],
        case_id=final_state.get("case_id"),
        mitigation_plan=final_state.get("mitigation_plan"),
        verification_summary={
            "identity": final_state.get("identity_result"),
            "risk": {
                "risk_level": (final_state.get("risk_result") or {}).get("risk_level")
            }
            if final_state.get("risk_result")
            else None,
            "latency_ms": latency_ms,
        },
        audit_trail=final_state["audit_trail"],
    )