
from services.document_ingestion_service import (
    DocumentIngestionService
)


def main():

    print("\n" + "=" * 60)
    print("INTELLICASE AI - DOCUMENT INGESTION TEST")
    print("=" * 60)

    result = DocumentIngestionService.load_documents()

    print("\nBATCH PROCESSING SUMMARY")
    print("-" * 60)

    print(f"Total documents : {result.total_count}")
    print(f"Successful      : {result.successful_count}")
    print(f"Failed          : {result.failed_count}")
    print(f"Success rate    : {result.success_rate}%")

    print("\nSUCCESSFULLY LOADED DOCUMENTS")
    print("-" * 60)

    for document in result.documents:

        print(f"\nFile       : {document.file_name}")
        print(f"Format     : {document.file_type.upper()}")
        print(f"Size       : {document.file_size} bytes")
        print(f"Words      : {document.word_count}")
        print(f"Characters : {document.character_count}")

        print(
            f"Preview    : {document.content[:100]}"
        )

    if result.failures:

        print("\nFAILED DOCUMENTS")
        print("-" * 60)

        for failure in result.failures:

            print(f"File  : {failure.file_name}")
            print(f"Error : {failure.error_type}")
            print(f"Reason: {failure.error_message}")
            print("-" * 40)


if __name__ == "__main__":
    main()
