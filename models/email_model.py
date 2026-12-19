from pydantic import BaseModel, ConfigDict, Field


class CustomerEmailData(BaseModel):
    """AI-generated customer complaint response email."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    subject: str = Field(
        min_length=1,
        description=(
            "Professional email subject reflecting "
            "the customer's complaint."
        )
    )

    body: str = Field(
        min_length=1,
        description=(
            "Complete professional customer response email "
            "including greeting, acknowledgement, issue summary, "
            "current status and closing."
        )
    )

    def to_text(self) -> str:
        """Convert the email into a readable text format."""

        return f"Subject: {self.subject}\n\n{self.body}"