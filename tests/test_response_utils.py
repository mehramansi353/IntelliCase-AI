from langchain_core.messages import AIMessage

from utils.response_utils import extract_text


def test_plain_text_response():

    response = AIMessage(
        content="IntelliCase AI"
    )

    assert extract_text(response) == "IntelliCase AI"


def test_structured_text_response():

    response = AIMessage(
        content=[
            {
                "type": "text",
                "text": "IntelliCase AI",
                "extras": {
                    "signature": "sample-signature"
                }
            }
        ]
    )

    assert extract_text(response) == "IntelliCase AI"


def test_multiple_text_blocks():

    response = AIMessage(
        content=[
            {"type": "text", "text": "Hello"},
            {"type": "text", "text": "World"}
        ]
    )

    assert extract_text(response) == "Hello\nWorld"


def test_empty_response():

    response = AIMessage(content="")

    assert extract_text(response) == ""


def test_whitespace_removal():

    response = AIMessage(
        content="  IntelliCase AI  "
    )

    assert extract_text(response) == "IntelliCase AI"


def test_ignore_non_text_blocks():

    response = AIMessage(
        content=[
            {
                "type": "reasoning",
                "reasoning": "Internal reasoning"
            },
            {
                "type": "text",
                "text": "Final response"
            }
        ]
    )

    assert extract_text(response) == "Final response"