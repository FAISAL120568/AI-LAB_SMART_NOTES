from django.test import TestCase
from django.urls import reverse

from .models import Note


class PinTests(TestCase):
    def setUp(self):
        self.old = Note.objects.create(title="Old note", body="first body")
        self.new = Note.objects.create(title="New note", body="second body")

    def test_pin_toggles(self):
        url = reverse("note_pin", args=[self.old.pk])
        self.client.post(url)
        self.old.refresh_from_db()
        self.assertTrue(self.old.pinned)
        self.client.post(url)
        self.old.refresh_from_db()
        self.assertFalse(self.old.pinned)

    def test_pin_needs_post(self):
        response = self.client.get(reverse("note_pin", args=[self.old.pk]))
        self.assertEqual(response.status_code, 405)

    def test_pinned_note_comes_first(self):
        self.old.pinned = True
        self.old.save()
        response = self.client.get(reverse("note_list"))
        self.assertEqual(list(response.context["notes"])[0], self.old)

    def test_pin_shows_message(self):
        response = self.client.post(reverse("note_pin", args=[self.old.pk]), follow=True)
        self.assertContains(response, "Note pinned.")


class ListPageTests(TestCase):
    def test_count_is_shown(self):
        Note.objects.create(title="A", body="a")
        Note.objects.create(title="B", body="b")
        response = self.client.get(reverse("note_list"))
        self.assertContains(response, "<strong>2</strong> notes")

    def test_empty_page_invites_first_note(self):
        response = self.client.get(reverse("note_list"))
        self.assertContains(response, "Create a note")

    def test_empty_search_offers_all_notes(self):
        Note.objects.create(title="A", body="a")
        response = self.client.get(reverse("note_list"), {"q": "zzz"})
        self.assertContains(response, "show all notes")


class MessageTests(TestCase):
    def test_create_shows_success(self):
        response = self.client.post(
            reverse("note_create"),
            {"title": "Hello", "body": "World"},
            follow=True,
        )
        self.assertContains(response, "Note saved.")

    def test_delete_shows_success(self):
        note = Note.objects.create(title="Bye", body="bye")
        response = self.client.post(reverse("note_delete", args=[note.pk]), follow=True)
        self.assertContains(response, "Note deleted.")