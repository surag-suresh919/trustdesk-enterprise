
from functools import lru_cache

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.core.config import settings


@lru_cache(maxsize=1)
def get_gemini_client():

    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    return genai.Client(
        api_key=settings.GEMINI_API_KEY
    )


def generate_text(prompt: str) -> str:

    client = get_gemini_client()

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    return response.text


def generate_structured_output(
    system_prompt: str,
    user_prompt: str,
    response_schema: type[BaseModel]
):

    client = get_gemini_client()

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.1,
            response_mime_type="application/json",
            response_schema=response_schema
        )
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    return response_schema.model_validate_json(
        response.text
    )
