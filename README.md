# AI-LAB Smart Notes

A small Django notes app with AI features. Built step by step from the "AI for Django Beginners" course.

## Features

- List, create, edit and delete notes (delete asks for confirmation and works only with POST).
- Search box: finds words in the title or in the text.
- AI summary: one button saves a short summary in the database.
- Ask about one note: the answer comes only from that note.
- AI tags: the AI returns a Python list (structured output) that is saved as text.
- Ask my notes: the AI searches all notes by itself with a tool, then answers.
- Better title (my own feature): the AI suggests 3 titles, and I choose one with a button.
- Friendly error messages when the AI fails. The old data is never lost.
- Pin notes: pinned notes stay at the top of the list.
- Green success messages after save, update, delete, summary, tags, title and pin.
- Note counter and a friendly empty page when there are no notes or no search results.
- Clean green and gold design with CSS animations (no JavaScript).

## Safety

- The API key is only in `.env`, which is not on GitHub.
- Every AI button is a POST form with a CSRF token.
- AI answers are shown as plain text, never with `|safe`.
- Long notes are cut to 4000 characters, and questions to 300 characters.
- The note is put between `<note>` tags in the prompt to reduce prompt injection.
- The page tells the user that the AI can make mistakes and that notes are sent to an AI company.
- Before going online, this app still needs `@login_required` on the AI buttons, a daily limit per user and `DEBUG=False`.

## Setup

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cd NotesApp
copy .env.example .env
python manage.py migrate
python manage.py loaddata sample_notes
python manage.py runserver
```

Open http://127.0.0.1:8000

## Practice mode

With `AI_PRACTICE_MODE=on` in `.env`, the app gives fake answers and does not call the AI. It is free and fast, and all tests use it.
To use the real AI, set `AI_PRACTICE_MODE=off` and put your own key in `ANTHROPIC_API_KEY` (only in `.env`).

## Tests

```
python manage.py test
```

35 tests. They never call the real AI.

## Check the AI answers

```
python manage.py check_ai
```

Asks the AI some questions and prints PASS or FAIL for each one. It needs practice mode off and a real key.

## Project files

- `lesson_02`, `lesson_06`, `lesson_07`: the exercises of the course.
- `lesson_06/notes_bugs`: three bugs fixed (wrong URL name, missing csrf token, wrong field name).
- `lesson_07/review.md`: review of the unsafe view.
- `NotesApp`: the main app.
- `AGENTS.md`: rules for coding agents.

## AI help

I used AI tools (a coding agent in VS Code and chat assistants) to explain, build and review parts of this project. I read every change, ran the tests myself and tried the pages in the browser.