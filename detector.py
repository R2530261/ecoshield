"""ML score + safety rules -> traffic-light verdict."""
import re

TEXT = {
    "SAFE": ("No scam signs found", "Still never share your PIN or OTP."),
    "CARE": ("CAREFUL: Call family first", "Call a number you know. Check your own balance."),
    "STOP": ("DANGER: STOP", "Do not send money, PIN or OTP. Do not tap links. Call 114."),
}
SENDERS = {"unknown", "ecocash", "saved", "new"}

def check(model, text: str, sender: str = "unknown") -> dict:
    low = text.lower()
    p = float(model.predict_proba([text])[0, 1])
    link = bool(re.search(r"https?:|www\.|bit\.|\.(com|co\.zw|net|ly|xyz|example)\b", low))
    # judged per sentence so a "do not share" line cannot hide a request elsewhere
    secret = any(
        re.search(r"\b(i-)?(pin|otp|code|password)\b", s)
        and re.search(r"send|reply|give|enter|share|tell|tumir|tiudz|thumel|isai", s)
        and not re.search(r"do not|don't|never|musa|usi|linga|ungab|ungaz", s)
        for s in re.split(r"[.!?\n]+", low))
    money = bool(re.search(r"\b(send|reverse|return|pay)\b|tumir|dzoser|thumel|ngicela|bhadhar", low))
    urgent = bool(re.search(r"\b(urgent|urgently|now|today)\b|izvozvi|kukurumidza|masinyane|khathesi|nhasi", low))
    reasons = [r for flag, r in (
        (secret, "Asks for your PIN or OTP"),
        (link, "Contains a link"),
        (urgent, "Pushes you to hurry"),
        (money, "Talks about sending or paying money"),
        (sender == "new", "New number")) if flag]
    if secret or p >= 0.8 or (sender == "new" and money):
        level = "STOP"
    elif p >= 0.35 or link or money or sender == "new" or re.search(r"received|matambira|usuthole", low):
        level = "CARE"
    else:
        level = "SAFE"
    return {"level": level, "text": TEXT[level], "reasons": reasons,
            "guess": "FAKE" if p >= 0.5 else "REAL", "confidence": round(100 * max(p, 1 - p))}

def redact(text: str) -> str:
    """Best-effort removal of numbers and links before a report is stored. Names are NOT detected."""
    text = re.sub(r"(https?://|www\.|bit\.)\S+", "[link]", text, flags=re.I)
    text = re.sub(r"\S+@\S+", "[email]", text)
    text = re.sub(r"(\+?263|\b0)[\s-]?7[\dxX](?:[\s-]?[\dxX]){7}", "077XXX XXXX", text)
    return re.sub(r"\d{4,}", "XXXX", text)


def check_incoming(model, text: str, sender: str) -> dict:
    """Automatic mode. ASSUMES the network has verified the sender ID, so never use with user-typed senders."""
    result = check(model, text, "new" if sender.startswith("07") else "unknown")
    asks = any("PIN or OTP" in r or "link" in r for r in result["reasons"])
    if sender == "EcoCash" and not asks:
        result |= {"level": "SAFE", "text": TEXT["SAFE"], "reasons": ["Sender verified as EcoCash (simulated)"]}
    return result
