from langchain_core.messages import BaseMessage


def extract_text(response: BaseMessage) -> str:
    """
    Extract text from an LLM response regardless
    of the provider-specific content format.
    """

    content = response.content

    # Handle plain string responses
    if isinstance(content, str):
        return content.strip()

    # Handle structured content blocks
    if isinstance(content, list):

        text_parts = []

        for block in content:

            if isinstance(block, str):
                text_parts.append(block)

            elif isinstance(block, dict):
                if block.get("type") == "text":
                    text_parts.append(
                        block.get("text", "")
                    )

        return "\n".join(text_parts).strip()

    raise TypeError(
        "Unsupported LLM response format."
    )