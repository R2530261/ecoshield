"""Train the model and write model/model.joblib + metrics.json.  Run: python -m ml.train"""
import json
from pathlib import Path
import joblib, pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, confusion_matrix
from sklearn.model_selection import GroupKFold, train_test_split
from sklearn.pipeline import make_pipeline
from ml.features import clean

ROOT = Path(__file__).resolve().parent.parent

def build():
    return make_pipeline(
        CountVectorizer(preprocessor=clean, token_pattern=r"[a-z]{2,}", ngram_range=(1, 2), binary=True),
        LogisticRegression(max_iter=2000))

def scores(y, p):
    return {"accuracy": accuracy_score(y, p), "precision": precision_score(y, p),
            "recall": recall_score(y, p), "cm": confusion_matrix(y, p, labels=[0, 1]).tolist()}

def main():
    df = pd.read_csv(ROOT / "data" / "ecoshield_dataset.csv")
    X, y = df.sms_text, (df.label == "FAKE").astype(int)
    a, b, c, d = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    random_split = scores(d, build().fit(a, c).predict(b))
    pred = y.copy()
    for tr, te in GroupKFold(5).split(X, y, groups=df.source):
        pred.iloc[te] = build().fit(X.iloc[tr], y.iloc[tr]).predict(X.iloc[te])
    out = ROOT / "model"
    out.mkdir(exist_ok=True)
    joblib.dump(build().fit(X, y), out / "model.joblib")
    metrics = {"Random 80/20 split": random_split, "Unseen wording (fairer)": scores(y, pred)}
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics))

if __name__ == "__main__":
    main()
