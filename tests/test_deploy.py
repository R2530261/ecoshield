import re
from app import create_app
from tests.test_app import app, client, post  # noqa: F401

def test_privacy_page(client):
    assert "not stored" in client.get("/privacy").get_data(as_text=True)

def test_login_attempts_limited(app, client):
    codes = [client.post("/admin", data={"password": "bad", "csrf": client.token}).status_code for _ in range(7)]
    assert codes[:5] == [200] * 5 and codes[5:] == [429, 429]

def test_proxy_header_ignored_unless_enabled(app, client):
    app.config["RATE_LIMIT"] = 1
    h = {"X-CSRF-Token": client.token}
    assert client.post("/api/check", json={"sms": "hi"}, headers=h | {"X-Forwarded-For": "1.1.1.1"}).status_code == 200
    assert client.post("/api/check", json={"sms": "hi"}, headers=h | {"X-Forwarded-For": "2.2.2.2"}).status_code == 429

def test_trains_itself_when_model_missing(tmp_path, monkeypatch):
    import shutil, pathlib, app as a
    root = tmp_path / "x"; shutil.copytree(pathlib.Path(a.__file__).parent, root, ignore=shutil.ignore_patterns(".venv", "model", "*.db", "__pycache__"))
    monkeypatch.setattr(a, "ROOT", root); monkeypatch.chdir(root)
    import ml.train as t; monkeypatch.setattr(t, "ROOT", root)
    create_app({"DATABASE": str(root / "t.db")})
    assert (root / "model" / "model.joblib").exists()
