import argparse

from pathlib import Path
from time import perf_counter

from config.settings import settings

from services.output_generation_service import (
    OutputGenerationService
)

from workflows.batch_processing_workflow import (
    BatchProcessingWorkflow
)

from utils.exceptions import IntelliCaseError
from utils.logger import get_logger


logger = get_logger(__name__)


def print_header():

    print("=" * 70)

    print(
        f"{settings.APP_NAME.upper()} "
        f"- VERSION {settings.APP_VERSION}"
    )

    print("AI-Powered Customer Complaint & Case Processing System")

    print("=" * 70)


def print_processing_summary(batch_result):

    print("\n" + "=" * 70)

    print("BATCH PROCESSING SUMMARY")

    print("=" * 70)

    print(
        f"Provider             : "
        f"{batch_result.provider.upper()}"
    )

    print(
        f"Execution mode       : "
        f"{batch_result.execution_mode.value}"
    )

    print(
        f"Total documents      : "
        f"{batch_result.total_count}"
    )

    print(
        f"Completed            : "
        f"{batch_result.completed_count}"
    )

    print(
        f"Partial success      : "
        f"{batch_result.partial_success_count}"
    )

    print(
        f"Failed               : "
        f"{batch_result.failed_count}"
    )

    print(
        f"Success rate         : "
        f"{batch_result.success_rate:.2f}%"
    )

    print(
        f"Customer complaints  : "
        f"{batch_result.complaint_count}"
    )

    print(
        f"Emails generated     : "
        f"{batch_result.email_count}"
    )

    print(
        f"Summaries generated  : "
        f"{batch_result.summary_count}"
    )

    print(
        f"Processing time      : "
        f"{batch_result.processing_time_seconds:.3f}s"
    )


def print_output_summary(output_result):

    print("\n" + "=" * 70)

    print("OUTPUT GENERATION SUMMARY")

    print("=" * 70)

    print(
        f"Structured JSON files : "
        f"{output_result.structured_data_count}"
    )

    print(
        f"Customer email files  : "
        f"{output_result.customer_email_count}"
    )

    print(
        f"Management summaries  : "
        f"{output_result.case_summary_count}"
    )

    print(
        f"Total files generated : "
        f"{output_result.total_files_generated}"
    )

    print(
        f"Output directory      : "
        f"{output_result.output_directory.resolve()}"
    )

    print(
        f"Consolidated report   : "
        f"{output_result.report_file}"
    )


def main() -> int:

    parser = argparse.ArgumentParser(
        description=(
            "IntelliCase AI - Customer Complaint "
            "and Case Processing System"
        )
    )

    parser.add_argument(
        "--provider",
        choices=["openai", "gemini"],
        default=settings.LLM_PROVIDER,
        help="Select the LLM provider."
    )

    parser.add_argument(
        "--mode",
        choices=["sequential", "parallel"],
        default=(
            "parallel"
            if settings.ENABLE_PARALLEL_PROCESSING
            else "sequential"
        ),
        help="Select the workflow execution mode."
    )

    parser.add_argument(
        "--input-dir",
        type=Path,
        default=settings.INPUT_DIRECTORY,
        help="Directory containing customer documents."
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=settings.OUTPUT_DIRECTORY,
        help="Dedicated directory for generated outputs."
    )

    args = parser.parse_args()

    start_time = perf_counter()

    print_header()

    print(f"\nProvider         : {args.provider.upper()}")
    print(f"Execution mode   : {args.mode.upper()}")
    print(f"Input directory  : {args.input_dir.resolve()}")
    print(f"Output directory : {args.output_dir.resolve()}")

    try:

        input_directory = args.input_dir.resolve()

        output_directory = args.output_dir.resolve()

        # Prevent output cleanup from affecting input data.

        if (
            input_directory == output_directory
            or output_directory.is_relative_to(input_directory)
            or input_directory.is_relative_to(output_directory)
        ):

            raise IntelliCaseError(
                "Input and output directories must be separate "
                "and must not contain one another."
            )

        workflow = BatchProcessingWorkflow(
            provider=args.provider,
            parallel=(args.mode == "parallel")
        )

        batch_result = workflow.process_batch(
            directory=input_directory
        )

        print_processing_summary(batch_result)

        if batch_result.total_count == 0:

            print("\nNo documents found for processing.")

            return 1

        output_service = OutputGenerationService(
            output_directory=output_directory
        )

        output_result = output_service.generate_outputs(
            batch_result
        )

        print_output_summary(output_result)

        total_time = perf_counter() - start_time

        print("\n" + "=" * 70)

        print(
            f"Total application execution time: "
            f"{total_time:.3f}s"
        )

        if batch_result.completed_count == batch_result.total_count:

            print("APPLICATION EXECUTION COMPLETED SUCCESSFULLY")

            logger.info(
                "Application execution completed successfully"
            )

            return 0

        print("APPLICATION EXECUTION COMPLETED WITH ERRORS")

        logger.warning(
            "Application execution completed with errors"
        )

        return 1

    except IntelliCaseError as error:

        logger.error(
            "Application execution failed | %s",
            type(error).__name__
        )

        print(f"\nApplication error: {error}")

        if error.__cause__ is not None:

            print(
                f"Underlying error type: "
                f"{type(error.__cause__).__name__}"
            )

        return 1

    except KeyboardInterrupt:

        print("\nApplication execution interrupted by user.")

        logger.warning("Application execution interrupted")

        return 130


if __name__ == "__main__":

    raise SystemExit(main())