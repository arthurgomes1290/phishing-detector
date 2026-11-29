"""Treina o classificador de phishing.

Uso:
    python src/train.py --data data/PhiUSIIL_Phishing_URL_Dataset.csv

O CSV precisa ter uma coluna com a URL e outra com o rótulo.
No PhiUSIIL: coluna "URL" e coluna "label", onde 1 = legítima e 0 = phishing.
Aqui convertemos para is_phishing (1 = phishing), que é mais intuitivo.
"""

import argparse
import json
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import ConfusionMatrixDisplay, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from features import MODEL_FEATURES, domain_of, model_features

ROOT = Path(__file__).resolve().parent.parent


def load_dataset(path: str, url_col: str, label_col: str, phishing_value: int,
                 sample: int | None) -> pd.DataFrame:
    df = pd.read_csv(path, usecols=[url_col, label_col])
    df = df.dropna()
    # O modelo só enxerga o domínio, então mantemos um exemplo por domínio
    # para não repetir a mesma linha no treino e no teste.
    df = df.assign(domain=df[url_col].map(domain_of)).drop_duplicates(subset="domain")
    if sample and sample < len(df):
        df = df.sample(sample, random_state=42)
    df["is_phishing"] = (df[label_col] == phishing_value).astype(int)
    return df.rename(columns={url_col: "url"})[["url", "is_phishing"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="Caminho do CSV")
    ap.add_argument("--url-col", default="URL")
    ap.add_argument("--label-col", default="label")
    ap.add_argument("--phishing-value", type=int, default=0,
                    help="Valor do rótulo que significa phishing (PhiUSIIL: 0)")
    ap.add_argument("--sample", type=int, default=None,
                    help="Usar só N linhas (útil para testar rápido)")
    args = ap.parse_args()

    df = load_dataset(args.data, args.url_col, args.label_col, args.phishing_value, args.sample)
    print(f"{len(df)} domínios únicos | phishing: {df.is_phishing.mean():.1%}")

    X = pd.DataFrame([model_features(u) for u in df.url])[MODEL_FEATURES]
    y = df.is_phishing

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42)

    model = RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=42,
                                   class_weight="balanced")
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    report = classification_report(y_test, y_pred, target_names=["legítima", "phishing"],
                                   digits=3)
    print(report)

    out = ROOT / "models"
    out.mkdir(exist_ok=True)
    joblib.dump(model, out / "model.joblib")

    # Matriz de confusão (bom para o README)
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    cm = confusion_matrix(y_test, y_pred)
    ConfusionMatrixDisplay(cm, display_labels=["legítima", "phishing"]).plot(cmap="Blues")
    plt.title("Matriz de confusão")
    plt.tight_layout()
    plt.savefig(reports / "confusion_matrix.png", dpi=150)
    plt.close()

    # Importância das features
    importances = pd.Series(model.feature_importances_, index=MODEL_FEATURES).sort_values()
    importances.plot.barh(figsize=(7, 6), color="#3b82f6")
    plt.title("Importância das features")
    plt.tight_layout()
    plt.savefig(reports / "feature_importance.png", dpi=150)
    plt.close()

    (reports / "metrics.json").write_text(json.dumps(
        classification_report(y_test, y_pred, output_dict=True), indent=2))
    print(f"Modelo salvo em {out / 'model.joblib'} | gráficos em {reports}/")


if __name__ == "__main__":
    main()
