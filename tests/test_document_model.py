
from datetime import timezone
from pathlib import Path

import pytest
from pydantic import ValidationError

from models.document_model import DocumentData


def create_document(**overrides):

    data = {
        "file_name": "sample.txt",
        "file_path": Path("sample.txt"),
        "file_type": "txt",
        "content": "Customer complaint details",
        "file_size": 26
    }

    data.update(overrides)

    return DocumentData(**data)


def test_valid_document():

    document = create_document()

    assert document.file_name == "sample.txt"
    assert document.file_type == "txt"
    assert document.file_size == 26


def test_word_count():

    document = create_document()

    assert document.word_count == 3


def test_character_count():

    document = create_document()

    assert document.character_count == 26


def test_invalid_file_type():

    with pytest.raises(ValidationError):
        create_document(file_type="jpg")


def test_empty_content():

    with pytest.raises(ValidationError):
        create_document(content="")


def test_negative_file_size():

    with pytest.raises(ValidationError):
        create_document(file_size=-1)


def test_loaded_at_timestamp():

    document = create_document()

    assert document.loaded_at is not None
    assert document.loaded_at.tzinfo == timezone.utc
