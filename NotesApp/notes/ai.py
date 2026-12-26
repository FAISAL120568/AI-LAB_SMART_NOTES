import anthropic
from django.conf import settings
from pydantic import BaseModel, ValidationError

SYSTEM = "You are a helpful study assistant. Use simple words."


class AIError(Exception):
    pass


def ask_ai(prompt):
    if settings.AI_PRACTICE_MODE:
        return "Practice mode: the AI answer will appear here."

    try:
        client = anthropic.Anthropic()
        response = client.messages.create(
            model=settings.AI_MODEL,
            max_tokens=2000,
            output_config={"effort": "low"},
            system=SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.AuthenticationError:
        raise AIError("The API key is not correct. Check your .env file.")
    except anthropic.RateLimitError:
        raise AIError("Too many requests. Wait a minute and try again.")
    except anthropic.APIStatusError:
        raise AIError("The AI service has a problem. Try again later.")
    except anthropic.APIConnectionError:
        raise AIError("Cannot reach the AI service. Check your internet.")

    if response.stop_reason != "end_turn":
        raise AIError("The AI did not finish its answer. Try again.")

    return get_text(response)


def get_text(response):
    text = ""
    for block in response.content:
        if block.type == "text":
            text += block.text
    return text


class TagList(BaseModel):
    tags: list[str]


def suggest_tags(note_text):
    if settings.AI_PRACTICE_MODE:
        return ["practice", "mode"]

    try:
        client = anthropic.Anthropic()
        response = client.messages.parse(
            model=settings.AI_MODEL,
            max_tokens=2000,
            output_config={"effort": "low"},
            messages=[
                {
                    "role": "user",
                    "content": f"Suggest 3 short tags for this note:\n\n{note_text}",
                }
            ],
            output_format=TagList,
        )
    except (anthropic.APIError, ValidationError):
        raise AIError("Could not get tags. Try again.")

    if response.stop_reason != "end_turn":
        raise AIError("Could not get tags. Try again.")

    return response.parsed_output.tags