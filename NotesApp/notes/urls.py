from django.urls import path

from . import views

urlpatterns = [
    path("", views.note_list, name="note_list"),
    path("new/", views.note_create, name="note_create"),
    path("ask/", views.ask_notes, name="ask_notes"),
    path("<int:pk>/", views.note_detail, name="note_detail"),
    path("<int:pk>/edit/", views.note_edit, name="note_edit"),
    path("<int:pk>/delete/", views.note_delete, name="note_delete"),
    path("<int:pk>/summarize/", views.note_summarize, name="note_summarize"),
    path("<int:pk>/ask/", views.note_ask, name="note_ask"),
    path("<int:pk>/tags/", views.note_tags, name="note_tags"),
    path("<int:pk>/titles/", views.note_titles, name="note_titles"),
    path("<int:pk>/use-title/", views.note_use_title, name="note_use_title"),
    path("<int:pk>/pin/", views.note_pin, name="note_pin"),
]