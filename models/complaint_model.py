from pydantic import BaseModel, ConfigDict, EmailStr, Field

from models.enums import ComplaintCategory, CaseStatus


class ComplaintData(BaseModel):
    """Structured business information extracted by an LLM."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    customer_name: str | None = Field(
        description="Customer name. Null if unavailable."
    )

    email: EmailStr | None = Field(
        description="Customer email. Null if missing or invalid."
    )

    phone_number: str | None = Field(
        description=(
            "Customer phone number exactly as provided. "
            "Null if unavailable."
        )
    )

    product_service: str | None = Field(
        description="Product or service associated with the case."
    )

    complaint_category: ComplaintCategory = Field(
        description="Standardized business complaint category."
    )

    issue_description: str | None = Field(
        description="Concise factual description of the issue or inquiry."
    )

    resolution_provided: str | None = Field(
        description=(
            "Resolution or action already taken. "
            "Null if no action is documented."
        )
    )

    is_complaint: bool = Field(
        description="True for a complaint, false for a non-complaint."
    )

    escalation_required: bool | None = Field(
        description=(
            "True if escalation is required or initiated. "
            "False if explicitly not required. "
            "Null if unknown."
        )
    )

    supporting_document_available: bool | None = Field(
        description=(
            "True if supporting evidence is reported as available. "
            "False if unavailable. Null if unknown."
        )
    )

    case_status: CaseStatus = Field(
        description="Current overall status of the customer case."
    )