"""Safe CAIMEx check. Run in your own terminal:  python check_caimex.py
Reads CAIMEX_API_KEY (and optional CAIMEX_BASE_URL, CAIMEX_MODEL) from your environment. Never prints the key."""
import json, os, sys, urllib.error, urllib.request

base = os.environ.get("CAIMEX_BASE_URL", "https://api.caimex.ai/v1").rstrip("/")
key = os.environ.get("CAIMEX_API_KEY")
if not key:
    sys.exit("Set CAIMEX_API_KEY first (PowerShell: $env:CAIMEX_API_KEY='...'). Do not paste it into chat or code.")
H = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}

def call(path, body=None):
    req = urllib.request.Request(base + path, None if body is None else json.dumps(body).encode(), H)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"{path} failed: HTTP {e.code} {e.read()[:300].decode(errors='replace')}")
    except Exception as e:
        sys.exit(f"{path} failed: {e}")

try:
    ids = [m.get("id") for m in call("/models").get("data", [])]
    print("Models available to your key:"); [print("  ", i) for i in ids[:30]]
except SystemExit as e:
    print("Could not list models (", e, "). Continuing with caimex/auto.")
model = os.environ.get("CAIMEX_MODEL") or "caimex/auto"
print("\nTesting model:", model)
out = call("/chat/completions", {"model": model, "max_tokens": 120, "messages": [
    {"role": "user", "content": "In 2 short sentences, why should someone never send their PIN to a number that texts them?"}]})
print(json.dumps(out, indent=2)[:1500])
print("\nIf this worked: set CAIMEX_BASE_URL, CAIMEX_API_KEY and CAIMEX_MODEL, restart the app.")
