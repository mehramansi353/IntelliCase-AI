from models.output_model import OutputGenerationResult


def test_default_output_counts(tmp_path):

    result = OutputGenerationResult(
        output_directory=tmp_path
    )

    assert result.structured_data_count == 0
    assert result.customer_email_count == 0
    assert result.case_summary_count == 0
    assert result.total_files_generated == 0
    assert result.report_file is None


def test_generated_file_counts(tmp_path):

    result = OutputGenerationResult(
        output_directory=tmp_path,

        structured_data_files=[
            tmp_path / "complaint_001.json"
        ],

        customer_email_files=[
            tmp_path / "complaint_001.txt"
        ],

        case_summary_files=[
            tmp_path / "summary_001.txt"
        ],

        report_file=tmp_path / "final_report.csv"
    )

    assert result.structured_data_count == 1
    assert result.customer_email_count == 1
    assert result.case_summary_count == 1
    assert result.total_files_generated == 4


def test_mutable_defaults_are_independent(tmp_path):

    first = OutputGenerationResult(
        output_directory=tmp_path
    )

    second = OutputGenerationResult(
        output_directory=tmp_path
    )

    first.structured_data_files.append(
        tmp_path / "complaint_001.json"
    )

    assert second.structured_data_files == []