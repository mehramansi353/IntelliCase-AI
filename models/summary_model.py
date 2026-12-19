from pydantic import BaseModel, ConfigDict, Field

from models.enums import CaseStatus


class CaseSummaryData(BaseModel):
    """AI-generated internal management case summary."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    case_overview: str = Field(
        min_length=1,
        description=(
            "Concise overview of the customer case."
        )
    )

    key_issue: str = Field(
        min_length=1,
        description=(
            "Primary customer complaint or inquiry."
        )
    )

    actions_taken: str = Field(
        min_length=1,
        description=(
            "Documented actions already taken. "
            "State if no action has been documented."
        )
    )

    current_status: CaseStatus = Field(
        description=(
            "Current overall status of the customer case."
        )
    )

    recommended_next_action: str = Field(
        min_length=1,
        description=(
            "Recommended next business action based "
            "on the documented case information."
        )
    )

    def to_text(self) -> str:
        """Convert the summary into a readable text format."""

        return (
            "MANAGEMENT CASE SUMMARY\n"
            "=======================\n\n"
            f"Case Overview:\n{self.case_overview}\n\n"
            f"Key Issue:\n{self.key_issue}\n\n"
            f"Actions Taken:\n{self.actions_taken}\n\n"
            f"Current Status:\n{self.current_status.value}\n\n"
            f"Recommended Next Action:\n"
            f"{self.recommended_next_action}"
        )