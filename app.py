"""EcoShield web app. Checked messages are never stored; only explicit, consented reports are."""
import csv, io, json, os, secrets, sqlite3, time
from collections import defaultdict, deque
from pathlib import Path
import joblib
from werkzeug.middleware.proxy_fix import ProxyFix
from flask import Flask, Response, abort, g, jsonify, redirect, render_template, request, session, url_for
import caimex
from detector import SENDERS, check, check_incoming, redact

ROOT = Path(__file__).resolve().parent
MAX_LEN = 1000
# Fixed server-side samples, so a browser cannot claim to be "EcoCash".
SAMPLES = {
    "scam": [
        ("077XXX XXXX", "URGENT: Your EcoCash is BLOCKED. Send your PIN to 077XXX XXXX to unblock today."),
        ("078XXX XXXX", "CONGRATS! Econet is giving you FREE 10GB data. Click http://free-data.example/claim now!"),
        ("077XXX XXXX", "Hi it's me, my phone died. Send $50 to 077XXX XXXX urgently please."),
        ("078XXX XXXX", "Econet: your SIM will be deactivated today. Reply with the OTP we just sent you."),
    ],
    "real": [
        ("EcoCash", "Confirmed. You have received US$20.00 from Victim 1. Ref AB123456.1234. New balance US$35.50."),
        ("EcoCash", "CashOut US$10.00 at Harare agent confirmed. Ref CD654321.4321. New wallet balance US$25.50."),
    ],
}
SCHEMA = """
CREATE TABLE IF NOT EXISTS checks(id INTEGER PRIMARY KEY, level TEXT NOT NULL, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY, sms TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL DEFAULT 'pending', at TEXT DEFAULT CURRENT_TIMESTAMP);
"""

def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD"),
        DATABASE=str(ROOT / "ecoshield.db"), MAX_CONTENT_LENGTH=16 * 1024,
        SESSION_COOKIE_SAMESITE="Strict", RATE_LIMIT=30, LOGIN_LIMIT=5,
        SESSION_COOKIE_SECURE=os.environ.get("SECURE_COOKIES") == "1")
    app.config.update(config or {})
    if os.environ.get("BEHIND_PROXY") == "1":  # only when a trusted host proxy sets X-Forwarded-For
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)
    if not (ROOT / "model" / "model.joblib").exists():
        from ml import train
        train.main()
    model = joblib.load(ROOT / "model" / "model.joblib")
    metrics = json.loads((ROOT / "model" / "metrics.json").read_text())
    with sqlite3.connect(app.config["DATABASE"]) as con:
        con.executescript(SCHEMA)
    hits = defaultdict(deque)
    logins = defaultdict(deque)  # per-process; use Redis if you run several workers

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
        return g.db

    @app.teardown_appcontext
    def close(_):
        if "db" in g:
            g.db.close()

    @app.before_request
    def guard():
        if request.method != "POST":
            return
        q, now = hits[request.remote_addr], time.time()
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= app.config["RATE_LIMIT"]:
            abort(429)
        q.append(now)
        sent = request.headers.get("X-CSRF-Token") or request.form.get("csrf", "")
        if not secrets.compare_digest(sent.encode(), session.get("csrf", secrets.token_hex()).encode()):
            abort(400, "Refresh the page and try again.")

    @app.after_request
    def headers(r):
        r.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
        r.headers["X-Content-Type-Options"] = "nosniff"
        r.headers["Cache-Control"] = "no-store"
        return r

    @app.context_processor
    def csrf():
        session.setdefault("csrf", secrets.token_hex(16))
        return {"csrf": session["csrf"]}

    def stats():
        total, stop = db().execute("SELECT COUNT(*), COALESCE(SUM(level='STOP'),0) FROM checks").fetchone()
        reports = db().execute("SELECT COUNT(*) FROM reports WHERE status='approved'").fetchone()[0]
        return {"total": total, "danger_pct": round(100 * stop / total) if total else 0, "reports": reports}

    def message():
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not isinstance(data.get("sms"), str):
            abort(400, "Send JSON with an 'sms' text field.")
        sms = data["sms"].strip()
        if not sms or len(sms) > MAX_LEN:
            abort(400, f"Message must be 1 to {MAX_LEN} characters.")
        return sms, data

    @app.get("/")
    def inbox():
        return render_template("inbox.html")

    @app.post("/api/simulate")
    def api_simulate():
        data = request.get_json(silent=True)
        kind = data.get("kind") if isinstance(data, dict) else None
        if kind not in ("scam", "real"):
            abort(400, "kind must be 'scam' or 'real'.")
        i = data.get("n") if type(data.get("n")) is int else 0
        sender, sms = SAMPLES[kind][i % len(SAMPLES[kind])]
        return jsonify(check_incoming(model, sms, sender) | {"sender": sender, "sms": sms})

    @app.get("/privacy")
    def privacy():
        return render_template("privacy.html")

    @app.get("/check")
    def index():
        return render_template("index.html", ai=caimex.enabled(), stats=stats(), metrics=metrics)

    @app.post("/api/check")
    def api_check():
        sms, data = message()
        sender = data.get("sender") if data.get("sender") in tuple(SENDERS) else "unknown"
        result = check(model, sms, sender)
        with db() as con:
            con.execute("INSERT INTO checks(level) VALUES (?)", (result["level"],))
        return jsonify(result | {"stats": stats()})

    @app.post("/api/report")
    def api_report():
        sms, data = message()
        if data.get("consent") is not True:
            abort(400, "Consent is required.")
        with db() as con:
            con.execute("INSERT OR IGNORE INTO reports(sms) VALUES (?)", (redact(sms),))
        return jsonify(ok=True)

    @app.post("/api/explain")
    def api_explain():
        sms, data = message()
        if data.get("consent") is not True:
            abort(400, "Consent is required.")
        level = check(model, sms)["level"]
        return jsonify(explanation=caimex.explain(redact(sms), level, "English"))

    @app.route("/admin", methods=["GET", "POST"])
    def admin():
        password = app.config["ADMIN_PASSWORD"]
        if not password:
            abort(404)  # admin is off until a password is configured
        error = None
        if request.method == "POST":
            if "password" in request.form:
                q, now = logins[request.remote_addr], time.time()
                while q and now - q[0] > 300:
                    q.popleft()
                if len(q) >= app.config["LOGIN_LIMIT"]:
                    abort(429, "Too many login attempts. Wait 5 minutes.")
                q.append(now)
                if secrets.compare_digest(request.form["password"].encode(), password.encode()):
                    session["admin"] = True
                    return redirect(url_for("admin"))
                error = "Wrong password"
            elif session.get("admin") and request.form.get("status") in ("approved", "rejected"):
                with db() as con:
                    con.execute("UPDATE reports SET status=? WHERE id=?",
                                (request.form["status"], request.form.get("id", type=int)))
                return redirect(url_for("admin"))
        rows = db().execute("SELECT id, sms, at FROM reports WHERE status='pending' ORDER BY id").fetchall() \
            if session.get("admin") else []
        return render_template("admin.html", logged_in=session.get("admin"), rows=rows, error=error)

    @app.get("/admin/export.csv")
    def export():
        if not session.get("admin"):
            abort(403)
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["sms_text", "reported_at"])
        for sms, at in db().execute("SELECT sms, at FROM reports WHERE status='approved'"):
            w.writerow(["'" + sms if sms[:1] in "=+-@" else sms, at])  # block spreadsheet formulas
        return Response(buf.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=approved_reports.csv"})

    @app.errorhandler(400)
    @app.errorhandler(413)
    @app.errorhandler(429)
    def api_error(e):
        return jsonify(error=e.description), e.code

    return app

if __name__ == "__main__":
    create_app().run(port=5000)
