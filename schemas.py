import operator
from typing import Annotated, Any, Literal, TypedDict
from pydantic import BaseModel, Field


class OnboardingRequest(BaseModel):
    prospect_name: str = Field(..., min_length=2, max_length=120, examples=["Juan Perez"])
    document_id: str = Field(..., min_length=5, max_length=20, examples=["1712345678"])
    product: str = Field(..., min_length=2, max_length=60, examples=["cuenta_ahorros"])

class OnboardingResponse(BaseModel):
    request_id: str
    session_id: str
    status: Literal["approved", "approved_with_conditions", "escalated", "rejected"]
    eligible: bool
    prospect_name: str
    document_id: str
    product: str
    client_message: str
    required_documents: list[str] = Field(default_factory=list)
    escalation_required: bool = False
    case_id: str | None = None
    mitigation_plan: str | None = None
    conversation_turns: int = 1
    verification_summary: dict[str, Any] = Field(default_factory=dict)
    audit_trail: list[str] = Field(default_factory=list)

#ESTADO COMPARTIDO ENTRE PASOS
class OnboardingState(TypedDict):
    request_id: str
    prospect_name: str
    document_id: str
    product: str
    identity_result: dict[str, Any] | None
    risk_result: dict[str, Any] | None
    documentation_result: dict[str, Any] | None
    eligible: bool
    status: str
    escalation_required: bool
    issue_type: str | None
    issue_detail: str | None
    case_id: str | None
    mitigation_plan: str | None
    client_message: str
    audit_trail: Annotated[list[str], operator.add]