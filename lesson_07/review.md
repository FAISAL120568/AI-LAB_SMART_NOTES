# Lesson 7: Review of unsafe_view.py

## Problems found
1. A secret API key is written inside the code. Anyone who sees the file can use it. It should live in a .env file.
2. SQL injection. The id from the user goes straight into an SQL command. The value `1 OR 1=1` would delete every note.
3. Deleting works through GET. Opening a link is enough to delete a note.
4. CSRF protection is turned off with @csrf_exempt. Another website can send the request for the user.
5. There is no login check. Anyone can delete any note.
6. User input is printed back in the page. An attacker can put a script there (XSS).

## Safe version
- Use @login_required and @require_POST.
- Use get_object_or_404 and note.delete() instead of raw SQL.
- Call it from a POST form with {% csrf_token %}.