from services.llm_factory import LLMFactory
from utils.response_utils import extract_text


def test_provider(provider: str):

    print("\n" + "=" * 50)
    print(f"Testing provider: {provider.upper()}")
    print("=" * 50)

    try:

        llm = LLMFactory.create_llm(provider)

        response = llm.invoke(
            "Reply with only this text: "
            "IntelliCase AI connection successful."
        )

        print(f"Provider: {provider}")
        # print(f"Response: {response.content}")

        response_text = extract_text(response)

        if not response_text:
            raise ValueError("LLM returned an empty text response.")

        print(f"Response: {response_text}")
        print("Status: SUCCESS")

    except Exception as error:

        print("Status: FAILED")
        print(f"Error type: {type(error).__name__}")


if __name__ == "__main__":

    test_provider("openai")
    test_provider("gemini")