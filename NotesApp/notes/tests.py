from django.test import TestCase
from django.urls import reverse

from .models import Note


class NoteTests(TestCase):
    def setUp(self):
        self.note = Note.objects.create(title="Python lists", body="A list keeps items in order.")

    def test_list_page_shows_the_note(self):
        response = self.client.get(reverse("note_list"))
        self.assertContains(response, "Python lists")

    def test_detail_page_shows_the_body(self):
        response = self.client.get(reverse("note_detail", args=[self.note.pk]))
        self.assertContains(response, "A list keeps items in order.")

    def test_can_create_a_note(self):
        self.client.post(reverse("note_create"), {"title": "Django", "body": "A web framework."})
        self.assertTrue(Note.objects.filter(title="Django").exists())

    def test_search_finds_words_in_the_title_and_body(self):
        Note.objects.create(title="Shopping", body="Milk and bread")
        response = self.client.get(reverse("note_list"), {"q": "milk"})
        self.assertContains(response, "Shopping")
        self.assertNotContains(response, "Python lists")

    def test_empty_search_shows_all_notes(self):
        Note.objects.create(title="Shopping", body="Milk and bread")
        response = self.client.get(reverse("note_list"), {"q": ""})
        self.assertContains(response, "Shopping")
        self.assertContains(response, "Python lists")

    def test_search_with_no_match_shows_message(self):
        response = self.client.get(reverse("note_list"), {"q": "zzz"})
        self.assertContains(response, "No notes found.")

    def test_can_edit_a_note(self):
        detail_url = reverse("note_detail", args=[self.note.pk])
        edit_url = reverse("note_edit", args=[self.note.pk])

        detail_response = self.client.get(detail_url)
        self.assertContains(detail_response, "Edit")

        edit_response = self.client.post(
            edit_url,
            {"title": "Updated title", "body": "Updated body"},
        )

        self.assertRedirects(edit_response, detail_url)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, "Updated title")
        self.assertEqual(self.note.body, "Updated body")

        page_response = self.client.get(edit_url)
        self.assertContains(page_response, "Edit note")