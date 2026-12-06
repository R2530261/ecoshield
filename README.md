# EcoShield (web prototype)

## Run
    python -m venv .venv
    source .venv/bin/activate          # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python -m ml.train
    python app.py                      # http://127.0.0.1:5000

## Admin (review reports at /admin)
Off until a password is set, then restart:

    export ADMIN_PASSWORD='long-random-password'    # PowerShell: $env:ADMIN_PASSWORD="..."

## Test
    python -m pytest -q

## Deploy (Linux)
    SECRET_KEY=... ADMIN_PASSWORD=... gunicorn -w 1 "app:create_app()"

Before going public: serve over HTTPS and set SESSION_COOKIE_SECURE=True in app.py; keep the SQLite
file on persistent storage; behind a proxy, configure ProxyFix or all users share one rate limit;
add a login attempt limit stricter than the general one; publish a privacy notice.

## Limits
- Trained on synthetic data only.
- Redaction removes numbers and links, not names. A human must review reports.
- Reports never retrain the model automatically (this prevents poisoning).
- "Total checks" counts button presses, not people.

Optional AI explanation: see docs/09_CAIMEx_integration.md. Start with START_HERE.md.
