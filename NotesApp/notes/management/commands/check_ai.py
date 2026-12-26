from django.conf import settings
from django.core.management.base import BaseCommand

from notes.ai import AIError, ask_all_notes

CASES = [
    ("Who will design the home page?", "Sara"),
    ("When must the first version of the website be ready?", "20 March"),
    ("What does Django return when no URL matches?", "404"),
    ("Which dictionary method returns None when a key is missing?", "get"),
    ("How much does the website cost?", "do not say"),
]


class Command(BaseCommand):
    help = "Ask the AI some questions and check the answers."

    def handle(self, *args, **options):
        if settings.AI_PRACTICE_MODE:
            self.stdout.write("Practice mode is on, so the answers would be fake.")
            self.stdout.write("Set AI_PRACTICE_MODE=off in .env and add your API key, then run again.")
            return

        passed = 0
        for question, expected in CASES:
            try:
                answer = ask_all_notes(question)
            except AIError as error:
                self.stdout.write(f"FAIL  {question}")
                self.stdout.write(f"      Error: {error}")
                continue

            if expected.lower() in answer.lower():
                passed += 1
                self.stdout.write(f"PASS  {question}")
            else:
                self.stdout.write(f"FAIL  {question}")
                self.stdout.write(f"      Answer: {answer}")

        self.stdout.write(f"{passed} of {len(CASES)} passed")