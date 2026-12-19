import argparse

from time import perf_counter

from config.settings import settings

from services.document_ingestion_service import (
    DocumentIngestionService
)

from services.batch_extraction_service import (
    BatchExtractionService
)

from utils.exceptions import IntelliCaseError


def main():

    parser = argparse.ArgumentParser(
        description="Test IntelliCase AI batch extraction"
    )

    parser.add_argument(
        "--provider",
        choices=["openai", "gemini"],
        default=settings.LLM_PROVIDER
    )

    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("INTELLICASE AI - BATCH EXTRACTION TEST")
    print("=" * 60)

    print(f"\nProvider: {args.provider.upper()}")

    start_time = perf_counter()

    try:

        ingestion_result = (
            DocumentIngestionService.load_documents()
        )

        if not ingestion_result.documents:

            print("No valid documents available for extraction.")

            return 1

        service = BatchExtractionService(
            provider=args.provider
        )

        extraction_result = service.extract_documents(
            ingestion_result.documents
        )

        total_time = round(
            perf_counter() - start_time,
            3
        )

        print("\nBATCH EXTRACTION SUMMARY")
        print("-" * 60)

        print(
            f"Documents discovered : "
            f"{ingestion_result.total_count}"
        )

        print(
            f"Ingestion failures   : "
            f"{ingestion_result.failed_count}"
        )

        print(
            f"Extraction attempted : "
            f"{extraction_result.total_count}"
        )

        print(
            f"Successful           : "
            f"{extraction_result.successful_count}"
        )

        print(
            f"Failed               : "
            f"{extraction_result.failed_count}"
        )

        print(
            f"Success rate         : "
            f"{extraction_result.success_rate}%"
        )

        print(
            f"Total execution time : "
            f"{total_time} seconds"
        )

        print("\nSTRUCTURED EXTRACTION RESULTS")
        print("-" * 60)

        for result in extraction_result.results:

            print(f"\nFile: {result.file_name}")

            print(
                f"Processing time: "
                f"{result.processing_time_seconds} seconds"
            )

            print(
                result.complaint_data.model_dump_json(
                    indent=4
                )
            )

            print("-" * 60)

        if ingestion_result.failures:

            print("\nINGESTION FAILURES")
            print("-" * 60)

            for failure in ingestion_result.failures:

                print(failure.model_dump_json(indent=4))

        if extraction_result.failures:

            print("\nEXTRACTION FAILURES")
            print("-" * 60)

            for failure in extraction_result.failures:

                print(failure.model_dump_json(indent=4))

        if (
            ingestion_result.failed_count > 0
            or extraction_result.failed_count > 0
        ):
            return 1

        return 0

    except IntelliCaseError as error:

        print(f"\nBatch processing failed: {error}")

        return 1


if __name__ == "__main__":
    raise SystemExit(main())