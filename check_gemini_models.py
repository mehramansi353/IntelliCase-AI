from google import genai

from config.settings import settings


client = genai.Client(
    api_key=settings.GOOGLE_API_KEY
)

print("\nAvailable Gemini Text Generation Models")
print("=" * 60)

for model in client.models.list():

    model_name = model.name or ""

    supported_actions = model.supported_actions or []

    if (
        "gemini" in model_name.lower()
        and "generateContent" in supported_actions
    ):

        print(model_name)

print("=" * 60)