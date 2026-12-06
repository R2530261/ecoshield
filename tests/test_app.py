import re, sqlite3
import pytest
from app import create_app
from detector import redact

@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "t.db"), "ADMIN_PASSWORD": "pw", "RATE_LIMIT": 1000})

@pytest.fixture
def client(app):
    c = app.test_client()
    c.token = re.search(r'name="csrf" content="(\w+)"', c.get("/check").get_data(as_text=True)).group(1)
    return c

def post(c, url, body):
    return c.post(url, json=body, headers={"X-CSRF-Token": c.token})

@pytest.mark.parametrize("sms,level", [
    ("Account yenyu yavharwa. Tumirai PIN yenyu ku 077XXX XXXX", "STOP"),
    ("Do not share this. Send your PIN to me", "STOP"),
    ("Ndiri kuuya mangwana amai", "SAFE")])
def test_verdicts(client, sms, level):
    assert post(client, "/api/check", {"sms": sms}).json["level"] == level

@pytest.mark.parametrize("body", [{}, {"sms": ""}, {"sms": 5}, {"sms": "a" * 1001}, []])
def test_bad_input(client, body):
    assert post(client, "/api/check", body).status_code == 400

def test_odd_sender(client):
    assert post(client, "/api/check", {"sms": "hi", "sender": []}).status_code == 200

def test_csrf(client):
    assert client.post("/api/check", json={"sms": "hi"}).status_code == 400

def test_checks_do_not_store_text(app, client):
    post(client, "/api/check", {"sms": "secretword"})
    assert "secretword" not in "\n".join(sqlite3.connect(app.config["DATABASE"]).iterdump())

def test_report_review_export(client):
    sms = "<script>x</script> send to 0771 234 567"
    assert post(client, "/api/report", {"sms": sms}).status_code == 400
    assert post(client, "/api/report", {"sms": sms, "consent": True}).status_code == 200
    assert client.get("/admin/export.csv").status_code == 403
    client.post("/admin", data={"password": "pw", "csrf": client.token})
    page = client.get("/admin").get_data(as_text=True)
    assert "&lt;script&gt;" in page and "234 567" not in page
    client.post("/admin", data={"id": 1, "status": "approved", "csrf": client.token})
    assert "077XXX XXXX" in client.get("/admin/export.csv").get_data(as_text=True)

@pytest.mark.parametrize("raw", ["0771234567", "+263 77 123 4567", "263771234567", "077-123-4567"])
def test_redact(raw):
    assert "4567" not in redact("call " + raw)

def test_rate_limit(app, client):
    app.config["RATE_LIMIT"] = 2
    codes = [post(client, "/api/check", {"sms": "hi"}).status_code for _ in range(3)]
    assert codes == [200, 200, 429]
