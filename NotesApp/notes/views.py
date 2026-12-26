from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .ai import AIError, ask_ai, ask_all_notes, clip, suggest_tags, suggest_titles
from .forms import NoteForm
from .models import Note


def note_list(request):
    query = request.GET.get("q", "").strip()
    notes = Note.objects.order_by("-pinned", "-created_at")
    if query:
        notes = notes.filter(Q(title__icontains=query) | Q(body__icontains=query))
    return render(request, "notes/note_list.html", {"notes": notes, "query": query})


def note_detail(request, pk):
    note = get_object_or_404(Note, pk=pk)
    return render(request, "notes/note_detail.html", {"note": note})


def note_create(request):
    if request.method == "POST":
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save()
            messages.success(request, "Note saved.")
            return redirect("note_detail", pk=note.pk)
    else:
        form = NoteForm()
    return render(
        request,
        "notes/note_form.html",
        {"form": form, "page_title": "New note"},
    )


def note_edit(request, pk):
    note = get_object_or_404(Note, pk=pk)
    if request.method == "POST":
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            note = form.save()
            messages.success(request, "Note updated.")
            return redirect("note_detail", pk=note.pk)
    else:
        form = NoteForm(instance=note)
    return render(
        request,
        "notes/note_form.html",
        {"form": form, "page_title": "Edit note"},
    )


@require_http_methods(["GET", "POST"])
def note_delete(request, pk):
    note = get_object_or_404(Note, pk=pk)
    if request.method == "POST":
        note.delete()
        messages.success(request, "Note deleted.")
        return redirect("note_list")
    return render(request, "notes/note_confirm_delete.html", {"note": note})


@require_POST
def note_summarize(request, pk):
    note = get_object_or_404(Note, pk=pk)
    prompt = f"Summarize this note in 2 short sentences. Use plain text.\n\n{clip(note.body)}"
    try:
        note.summary = ask_ai(prompt)
        note.save()
        messages.success(request, "Summary saved.")
    except AIError as error:
        messages.error(request, str(error))
    return redirect("note_detail", pk=note.pk)


@require_POST
def note_ask(request, pk):
    note = get_object_or_404(Note, pk=pk)
    question = request.POST.get("question", "").strip()[:300]
    answer = ""
    if question:
        prompt = f"""Answer the question using only the note below.
If the answer is not in the note, say "The note does not say."
Use plain text.

<note>
{clip(note.body)}
</note>

Question: {question}"""
        try:
            answer = ask_ai(prompt)
        except AIError as error:
            messages.error(request, str(error))
    return render(
        request,
        "notes/note_detail.html",
        {"note": note, "question": question, "answer": answer},
    )


@require_POST
def note_tags(request, pk):
    note = get_object_or_404(Note, pk=pk)
    try:
        tags = suggest_tags(clip(note.body))
        note.tags = ", ".join(tags)[:200]
        note.save()
        messages.success(request, "Tags saved.")
    except AIError as error:
        messages.error(request, str(error))
    return redirect("note_detail", pk=note.pk)


@require_POST
def note_titles(request, pk):
    note = get_object_or_404(Note, pk=pk)
    titles = []
    try:
        titles = suggest_titles(clip(note.body))
    except AIError as error:
        messages.error(request, str(error))
    return render(
        request,
        "notes/note_detail.html",
        {"note": note, "titles": titles},
    )


@require_POST
def note_use_title(request, pk):
    note = get_object_or_404(Note, pk=pk)
    title = request.POST.get("title", "").strip()[:200]
    if title:
        note.title = title
        note.save()
        messages.success(request, "Title changed.")
    return redirect("note_detail", pk=note.pk)








@require_POST
def note_pin(request, pk):
    note = get_object_or_404(Note, pk=pk)
    note.pinned = not note.pinned
    note.save()
    messages.success(request, "Note pinned." if note.pinned else "Note unpinned.")
    return redirect("note_detail", pk=note.pk)








def ask_notes(request):
    question = request.POST.get("question", "").strip()[:300]
    answer = ""
    if question:
        try:
            answer = ask_all_notes(question)
        except AIError as error:
            messages.error(request, str(error))
    return render(request, "notes/ask_notes.html", {"question": question, "answer": answer})