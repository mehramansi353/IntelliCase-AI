import argparse

from config.settings import settings

from loaders.document_loader import DocumentLoader

from services.structured_extraction_service import (
    StructuredExtractionService
)

from services.case_summary_service import (
    CaseSummaryService
)

from utils.exceptions import IntelliCaseError


def main():

    parser = argparse.ArgumentParser(
        description="Test IntelliCase AI management summary"
    )

    parser.add_argument(
        "--provider",
        choices=["openai", "gemini"],
        default=settings.LLM_PROVIDER
    )

    parser.add_argument(
        "--file",
        default="complaint_001.txt"
    )

    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("INTELLICASE AI - MANAGEMENT SUMMARY TEST")
    print("=" * 60)

    print(f"\nProvider : {args.provider.upper()}")
    print(f"Document : {args.file}")

    try:

        file_path = settings.INPUT_DIRECTORY / args.file

        document = DocumentLoader.load_document(file_path)

        extraction_service = StructuredExtractionService(
            provider=args.provider
        )

        complaint = extraction_service.extract(document)

        print("\nSTRUCTURED COMPLAINT DATA")
        print("-" * 60)

        print(complaint.model_dump_json(indent=4))

        summary_service = CaseSummaryService(
            provider=args.provider
        )

        summary = summary_service.generate_summary(
            document,
            complaint
        )

        print("\nGENERATED MANAGEMENT SUMMARY")
        print("-" * 60)

        print(summary.to_text())

        print("\nSTATUS CONSISTENCY CHECK")
        print("-" * 60)

        print(
            f"Extracted status : "
            f"{complaint.case_status.value}"
        )

        print(
            f"Summary status   : "
            f"{summary.current_status.value}"
        )

        print(
            f"Status match     : "
            f"{complaint.case_status == summary.current_status}"
        )

        print("\nResponse type:", type(summary).__name__)

        print("\nManagement summary generation successful.")

        return 0

    except IntelliCaseError as error:

        print(f"\nProcessing failed: {error}")

        if error.__cause__ is not None:

            print(
                "Underlying error type:",
                type(error.__cause__).__name__
            )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())