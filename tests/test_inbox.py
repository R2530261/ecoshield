import pytest
from tests.test_app import app, client, post  # noqa: F401

@pytest.mark.parametrize("n", range(4))
def test_scams_are_red(client, n):
    assert post(client, "/api/simulate", {"kind": "scam", "n": n}).json["level"] == "STOP"

@pytest.mark.parametrize("n", range(2))
def test_real_ecocash_is_green(client, n):
    assert post(client, "/api/simulate", {"kind": "real", "n": n}).json["level"] == "SAFE"

def test_paste_mode_does_not_trust_claimed_sender(client):
    sms = "Confirmed. You have received US$800.00. New balance US$900.00."
    assert post(client, "/api/check", {"sms": sms, "sender": "ecocash"}).json["level"] == "CARE"

def test_bad_kind(client):
    assert post(client, "/api/simulate", {"kind": "x"}).status_code == 400

def test_inbox_page(client):
    assert "Simulate Scammer SMS" in client.get("/").get_data(as_text=True)
