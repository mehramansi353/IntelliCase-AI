import argparse

from config.settings import settings

from loaders.document_loader import DocumentLoader

from services.structured_extraction_service import (
    StructuredExtractionService
)

from services.customer_email_service import (
    CustomerEmailService
)

from utils.exceptions import IntelliCaseError


def main():

    parser = argparse.ArgumentParser(
        description="Test IntelliCase AI customer email generation"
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
    print("INTELLICASE AI - CUSTOMER EMAIL GENERATION TEST")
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

        email_service = CustomerEmailService(
            provider=args.provider
        )

        email = email_service.generate_email(
            document,
            complaint
        )

        if email is None:

            print("\nEmail generation skipped.")
            print("Reason: Document is not a complaint.")

            return 0

        print("\nGENERATED CUSTOMER EMAIL")
        print("-" * 60)

        print(email.to_text())

        print("\nResponse type:", type(email).__name__)

        print("\nCustomer email generation successful.")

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