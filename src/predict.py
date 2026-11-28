"""Classifica URLs pela linha de comando.

Uso:
    python src/predict.py "http://paypa1-login.verify-account.xyz/signin"
"""

import sys
from pathlib import Path

import joblib
import pandas as pd

from features import FEATURE_NAMES, explain, extract_features

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "model.joblib"
_model = None


def load_model():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError("Modelo não encontrado. Rode antes: python src/train.py --data ...")
        _model = joblib.load(MODEL_PATH)
    return _model


def classify(url: str) -> dict:
    feats = extract_features(url)
    X = pd.DataFrame([feats])[FEATURE_NAMES]
    prob = float(load_model().predict_proba(X)[0][1])
    return {
        "url": url,
        "phishing": prob >= 0.5,
        "probabilidade_phishing": round(prob, 3),
        "sinais_suspeitos": explain(feats),
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    for u in sys.argv[1:]:
        r = classify(u)
        status = "⚠️  SUSPEITA" if r["phishing"] else "✅ provavelmente legítima"
        print(f"\n{u}\n  {status} ({r['probabilidade_phishing']:.0%} de chance de phishing)")
        for m in r["sinais_suspeitos"]:
            print(f"  - {m}")
