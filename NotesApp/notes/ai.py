import anthropic
from anthropic import beta_tool
from django.conf import settings
from django.db.models import Q
from pydantic import BaseModel, ValidationError

from .models import Note

SYSTEM = "You are a helpful study assistant. Use simple words."
MAX_NOTE_CHARS = 4000


class AIError(Exception):
    pass


def clip(text):
    return text[:MAX_NOTE_CHARS]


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

    print("Tokens in:", response.usage.input_tokens, "out:", response.usage.output_tokens)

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


class TitleList(BaseModel):
    titles: list[str]


def suggest_titles(note_text):
    if settings.AI_PRACTICE_MODE:
        return ["Practice title one", "Practice title two", "Practice title three"]

    prompt = f"""Suggest 3 better titles for the note below.
Each title must be short and clear, with at most 8 words.
Use only what the note says.

<note>
{note_text}
</note>"""

    try:
        client = anthropic.Anthropic()
        response = client.messages.parse(
            model=settings.AI_MODEL,
            max_tokens=2000,
            output_config={"effort": "low"},
            messages=[{"role": "user", "content": prompt}],
            output_format=TitleList,
        )
    except (anthropic.APIError, ValidationError):
        raise AIError("Could not get titles. Try again.")

    if response.stop_reason != "end_turn":
        raise AIError("Could not get titles. Try again.")

    return response.parsed_output.titles[:3]


SEARCH_SYSTEM = """Answer questions about the user's notes.
Search the notes first, and use only what they say.
If the answer is not there, say "The notes do not say."
Use plain text and short sentences."""


@beta_tool
def search_notes(word: str) -> str:
    """Find notes that contain a word in the title or in the text.

    Args:
        word: One word to look for, for example "meeting".
    """
    print("The AI searched for:", word)
    notes = Note.objects.filter(Q(title__icontains=word) | Q(body__icontains=word))[:5]
    if not notes:
        return "No notes found. Try another word."
    return "\n\n".join(f"Title: {note.title}\n{clip(note.body)}" for note in notes)


def ask_all_notes(question):
    if settings.AI_PRACTICE_MODE:
        return "Practice mode: the AI answer will appear here."

    try:
        client = anthropic.Anthropic()
        runner = client.beta.messages.tool_runner(
            model=settings.AI_MODEL,
            max_tokens=2000,
            max_iterations=5,
            thread=False,
            output_config={"effort": "low"},
            system=SEARCH_SYSTEM,
            tools=[search_notes],
            messages=[{"role": "user", "content": question}],
        )
        response = runner.until_done()
    except anthropic.APIError:
        raise AIError("The AI could not search your notes. Try again.")

    if response.stop_reason != "end_turn":
        raise AIError("The AI did not finish its answer. Try again.")

    return get_text(response)