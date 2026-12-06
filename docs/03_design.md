# Design
Browser -> Flask (app.py) -> detector.py (Logistic Regression + rules) -> SQLite.
Optional: Flask -> redact -> caimex.py -> AI service.

API (POST, JSON, X-CSRF-Token header): /api/check {sms, sender}; /api/report {sms, consent};
/api/explain {sms, language, consent}. Pages: / , /admin, /admin/export.csv.

Tables: checks(id, level, at); reports(id, sms, status, at).

Verdict: RED if it asks for PIN/OTP, model probability >= 0.8, or new number talking about money.
YELLOW if probability >= 0.35, link, money request, new number, or "received money" wording. Else GREEN.

Decisions: rules back up a weak model; the AI never changes the verdict; no automatic retraining (poisoning).
Pages: / (inbox simulation), /check, /admin. Added: POST /api/simulate {kind, n}. See 15_automatic_mode.md.
