"""API REST do detector.

Uso:
    uvicorn api:app --app-dir src --reload
Depois abra http://127.0.0.1:8000/docs para testar pelo navegador.
"""

from fastapi import FastAPI
from pydantic import BaseModel, Field

from predict import classify

app = FastAPI(title="Detector de Phishing", version="0.1.0",
              description="Classifica URLs como phishing ou legítimas usando machine learning.")


class URLRequest(BaseModel):
    url: str = Field(..., min_length=3, examples=["http://seguro-banco.verificar-conta.xyz/login"])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(req: URLRequest):
    return classify(req.url)
