import argparse

from config.settings import settings

from loaders.document_loader import DocumentLoader

from services.structured_extraction_service import (
    StructuredExtractionService
)

from utils.exceptions import IntelliCaseError


def main():

    parser = argparse.ArgumentParser(
        description="Test IntelliCase AI structured extraction"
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
    print("INTELLICASE AI - STRUCTURED EXTRACTION TEST")
    print("=" * 60)

    print(f"\nProvider : {args.provider.upper()}")
    print(f"Document : {args.file}")

    try:

        file_path = settings.INPUT_DIRECTORY / args.file

        document = DocumentLoader.load_document(file_path)

        service = StructuredExtractionService(
            provider=args.provider
        )

        result = service.extract(document)

        print("\nSTRUCTURED EXTRACTION RESULT")
        print("-" * 60)

        print(result.model_dump_json(indent=4))

        print("\nResponse type:", type(result).__name__)

        print("\nStructured extraction successful.")

        return 0

    except IntelliCaseError as error:

        print("\nStructured extraction failed.")
        print(f"Error: {error}")

        if error.__cause__ is not None:

            print(
                "Underlying error type:",
                type(error.__cause__).__name__
            )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())