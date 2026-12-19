import argparse

from config.settings import settings

from loaders.document_loader import DocumentLoader

from workflows.case_processing_workflow import (
    CaseProcessingWorkflow
)

from workflows.batch_processing_workflow import (
    BatchProcessingWorkflow
)

from models.enums import ProcessingStatus

from utils.exceptions import IntelliCaseError


def print_case_result(result):

    print("\n" + "-" * 65)

    print(f"Document          : {result.file_name}")
    print(f"Provider          : {result.provider.upper()}")
    print(f"Execution mode    : {result.execution_mode.value}")
    print(f"Processing status : {result.processing_status.value}")
    print(f"Processing time   : {result.processing_time_seconds}s")

    print("\nTASK EXECUTION DETAILS")

    for task in result.task_results:

        print(
            f"  {task.task_name:<32}"
            f"{task.status.value:<10}"
            f"{task.processing_time_seconds:.3f}s"
        )

        if task.error_message:
            print(f"    Details: {task.error_message}")

    if result.complaint_data is not None:

        print("\nSTRUCTURED COMPLAINT DATA")

        print(
            result.complaint_data.model_dump_json(indent=4)
        )

    if result.customer_email is not None:

        print("\nCUSTOMER EMAIL")

        print(result.customer_email.to_text())

    if result.case_summary is not None:

        print("\nMANAGEMENT SUMMARY")

        print(result.case_summary.to_text())

    if result.warnings:

        print("\nWORKFLOW WARNINGS")

        for warning in result.warnings:
            print(f"  - {warning}")


def main():

    parser = argparse.ArgumentParser(
        description="Test IntelliCase AI workflow orchestration"
    )

    parser.add_argument(
        "--provider",
        choices=["openai", "gemini"],
        default=settings.LLM_PROVIDER
    )

    parser.add_argument(
        "--mode",
        choices=["sequential", "parallel"],
        default=(
            "parallel"
            if settings.ENABLE_PARALLEL_PROCESSING
            else "sequential"
        )
    )

    parser.add_argument(
        "--file",
        default=None,
        help="Process a single document. Omit for batch processing."
    )

    args = parser.parse_args()

    parallel = args.mode == "parallel"

    print("\n" + "=" * 65)
    print("INTELLICASE AI - WORKFLOW ORCHESTRATION TEST")
    print("=" * 65)

    print(f"\nProvider : {args.provider.upper()}")
    print(f"Mode     : {args.mode.upper()}")

    try:

        if args.file:

            document = DocumentLoader.load_document(
                settings.INPUT_DIRECTORY / args.file
            )

            workflow = CaseProcessingWorkflow(
                provider=args.provider,
                parallel=parallel
            )

            result = workflow.process_document(document)

            print_case_result(result)

            return (
                0
                if result.processing_status
                == ProcessingStatus.COMPLETED
                else 1
            )

        workflow = BatchProcessingWorkflow(
            provider=args.provider,
            parallel=parallel
        )

        result = workflow.process_batch()

        for case in result.cases:
            print_case_result(case)

        if result.ingestion_failures:

            print("\nDOCUMENT INGESTION FAILURES")

            for failure in result.ingestion_failures:

                print(
                    f"{failure.file_name} | "
                    f"{failure.error_type} | "
                    f"{failure.error_message}"
                )

        print("\n" + "=" * 65)
        print("BATCH PROCESSING SUMMARY")
        print("=" * 65)

        print(f"Total documents    : {result.total_count}")
        print(f"Completed          : {result.completed_count}")
        print(f"Partial success    : {result.partial_success_count}")
        print(f"Failed             : {result.failed_count}")
        print(f"Success rate       : {result.success_rate}%")
        print(f"Complaints         : {result.complaint_count}")
        print(f"Emails generated   : {result.email_count}")
        print(f"Summaries generated: {result.summary_count}")
        print(f"Total time         : {result.processing_time_seconds}s")

        return (
            0
            if result.total_count > 0
            and result.completed_count == result.total_count
            else 1
        )

    except IntelliCaseError as error:

        print(f"\nWorkflow execution failed: {error}")

        if error.__cause__ is not None:

            print(
                "Underlying error type:",
                type(error.__cause__).__name__
            )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())