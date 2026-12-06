import re

def clean(s: str) -> str:
    s = s.lower()
    s = re.sub(r"(https?://|www\.|bit\.)\S+", " linktoken ", s)
    s = re.sub(r"07[1378][0-9x]\s?[0-9x]{3}\s?[0-9x]{3,4}", " phonetoken ", s)
    s = re.sub(r"(us\$|zig|\$)\s?[0-9][0-9.,]*", " moneytoken ", s)
    return re.sub(r"[0-9]+", " numtoken ", s)
