# My answers to the lessons

## Lesson 5: understand the notes app

- `/2/` runs `note_detail`. The file `notes/urls.py` connects the path `<int:pk>/` to it.
- `/99/` shows a 404 page, because of `get_object_or_404`.
- The line `note = form.save()` in `note_create` saves a new note.
- After saving, the code redirects. A page refresh then does not send the form again, so the note is not saved twice.

## Lesson 6: three bugs

1. Home page error (`NoReverseMatch`): the template used the URL name `detail`, but the real name is `note_detail`.
2. 403 Forbidden when saving: the form had no `{% csrf_token %}`. I did not use `csrf_exempt`, because it turns the protection off.
3. Note text missing: the template used `note.text`, but the model field is `body`. Django templates show nothing when a name is wrong, so there was no error.

## Lesson 7: search and unsafe code

- I added a search box that looks in the title and in the body. An empty search shows all notes.
- The review of `unsafe_view.py` is in `lesson_07/review.md`.

## Lessons 8 and 9: working with a coding agent

- I wrote `AGENTS.md` with the project rules, and saved my work with Git before every task.
- The agent added the edit page and the safe delete page. I read the plan, approved each change, read the diff, ran the tests myself and tried the pages in the browser.
- The delete page uses GET to ask "are you sure?" and POST to delete. It has a csrf token and a Cancel link. The title with `<b>` tags is shown as text.

## Lesson 10: tech stack for the AI features

- Django is the web app, `anthropic` is the SDK, `python-dotenv` reads the secrets, `pydantic` came with `anthropic`.
- The project uses SQLite.
- This app needs only the four basic parts: a model, the SDK, Django and SQLite.

## Lesson 13 to 17: what I built

- Summary button, error handling, ask one note, tags as a Python list, and ask all notes with a search tool.
- The AI never runs the search itself. My code runs `search_notes`, so I decide what is allowed.

## Lesson 18: cost of one summary call

Model prices are for 1 million tokens. A summary uses about 300 tokens in and 100 tokens out.

- Claude Opus 5.6 (4 dollars in, 20 dollars out): (300 x 4 + 100 x 20) / 1,000,000 = 0.0032 dollars per call, 3.20 dollars for 1,000 calls.
- Claude Haiku 5.5 (0.10 dollars in, 0.50 dollars out): (300 x 0.10 + 100 x 0.50) / 1,000,000 = 0.00008 dollars per call, 0.08 dollars for 1,000 calls.

## Lesson 19: my own feature

"Better title": the user clicks "Suggest titles" and sees 3 titles in a list. The AI answer is a Python list (structured output). The title is saved only when the user clicks "Use this title".