from pathlib import Path

from pydantic import BaseModel, Field


class OutputGenerationResult(BaseModel):

    output_directory: Path

    structured_data_files: list[Path] = Field(
        default_factory=list
    )

    customer_email_files: list[Path] = Field(
        default_factory=list
    )

    case_summary_files: list[Path] = Field(
        default_factory=list
    )

    report_file: Path | None = None

    @property
    def structured_data_count(self) -> int:

        return len(self.structured_data_files)

    @property
    def customer_email_count(self) -> int:

        return len(self.customer_email_files)

    @property
    def case_summary_count(self) -> int:

        return len(self.case_summary_files)

    @property
    def total_files_generated(self) -> int:

        return (
            self.structured_data_count
            + self.customer_email_count
            + self.case_summary_count
            + (1 if self.report_file is not None else 0)
        )