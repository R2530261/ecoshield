"""Score the FULL system (model + rules) on a labelled CSV.  python -m ml.evaluate data/yourfile.csv
A REAL message counts as a false alarm only if red; a FAKE counts as missed only if green."""
import sys
import joblib, pandas as pd
from detector import check

model = joblib.load("model/model.joblib")
df = pd.read_csv(sys.argv[1])
if df.empty:
    sys.exit("The file has no messages yet.")
label_col = "label" if "label" in df else "expected"
sender = df["sender"] if "sender" in df else ["unknown"] * len(df)
levels = [check(model, t, s)["level"] for t, s in zip(df.sms_text, sender)]
print(pd.crosstab(df[label_col], pd.Series(levels, index=df.index, name="verdict")))
