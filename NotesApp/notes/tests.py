from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse

from .ai import AIError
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

    def test_delete_confirmation_does_not_delete_the_note(self):
        delete_url = reverse("note_delete", args=[self.note.pk])

        response = self.client.get(delete_url)

        self.assertContains(response, "Python lists")
        self.assertContains(response, "Cancel")
        self.assertEqual(Note.objects.filter(pk=self.note.pk).count(), 1)

        detail_response = self.client.get(reverse("note_detail", args=[self.note.pk]))
        self.assertContains(detail_response, "Delete")

    def test_post_deletes_the_note_and_redirects_to_the_list(self):
        response = self.client.post(reverse("note_delete", args=[self.note.pk]))

        self.assertRedirects(response, reverse("note_list"))
        self.assertFalse(Note.objects.filter(pk=self.note.pk).exists())


@override_settings(AI_PRACTICE_MODE=True)
class AITests(TestCase):
    def setUp(self):
        self.note = Note.objects.create(title="Python lists", body="A list keeps items in order.")

    def test_summarize_saves_the_answer(self):
        self.client.post(reverse("note_summarize", args=[self.note.pk]))
        self.note.refresh_from_db()
        self.assertIn("Practice mode", self.note.summary)

    def test_summarize_needs_post(self):
        response = self.client.get(reverse("note_summarize", args=[self.note.pk]))
        self.assertEqual(response.status_code, 405)

    @patch("notes.views.ask_ai", side_effect=AIError("The AI service has a problem."))
    def test_ai_error_shows_a_message_and_keeps_the_old_summary(self, mock_ask):
        self.note.summary = "Old summary"
        self.note.save()

        response = self.client.post(reverse("note_summarize", args=[self.note.pk]), follow=True)

        self.assertContains(response, "The AI service has a problem.")
        self.note.refresh_from_db()
        self.assertEqual(self.note.summary, "Old summary")

    def test_ask_about_a_note_shows_the_question_and_answer(self):
        response = self.client.post(
            reverse("note_ask", args=[self.note.pk]),
            {"question": "What is a list?"},
        )
        self.assertContains(response, "What is a list?")
        self.assertContains(response, "Practice mode")

    @patch("notes.views.ask_ai")
    def test_ask_with_an_empty_question_does_not_call_the_ai(self, mock_ask):
        self.client.post(reverse("note_ask", args=[self.note.pk]), {"question": "   "})
        mock_ask.assert_not_called()

    @patch("notes.views.ask_ai")
    def test_ask_puts_the_note_inside_note_tags(self, mock_ask):
        mock_ask.return_value = "An answer"
        self.client.post(reverse("note_ask", args=[self.note.pk]), {"question": "What is a list?"})
        prompt = mock_ask.call_args[0][0]
        self.assertIn("<note>", prompt)
        self.assertIn("A list keeps items in order.", prompt)

    def test_tags_are_saved_as_text(self):
        self.client.post(reverse("note_tags", args=[self.note.pk]))
        self.note.refresh_from_db()
        self.assertEqual(self.note.tags, "practice, mode")

    @patch("notes.views.suggest_tags", side_effect=AIError("Could not get tags. Try again."))
    def test_tags_error_shows_a_message_and_keeps_old_tags(self, mock_tags):
        self.note.tags = "old"
        self.note.save()

        response = self.client.post(reverse("note_tags", args=[self.note.pk]), follow=True)

        self.assertContains(response, "Could not get tags. Try again.")
        self.note.refresh_from_db()
        self.assertEqual(self.note.tags, "old")

    def test_ask_all_notes_page_shows_the_answer(self):
        response = self.client.post(reverse("ask_notes"), {"question": "Who is Sara?"})
        self.assertContains(response, "Who is Sara?")
        self.assertContains(response, "Practice mode")

    def test_ask_all_notes_page_opens(self):
        response = self.client.get(reverse("ask_notes"))
        self.assertContains(response, "Ask my notes")