from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import NoteForm
from .models import Note


def note_list(request):
    query = request.GET.get("q", "").strip()
    notes = Note.objects.order_by("-created_at")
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
            return redirect("note_detail", pk=note.pk)
    else:
        form = NoteForm(instance=note)
    return render(
        request,
        "notes/note_form.html",
        {"form": form, "page_title": "Edit note"},
    )