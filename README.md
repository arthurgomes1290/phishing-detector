# 🎣 Detector de Phishing com Machine Learning

> 🚧 **Em desenvolvimento**

Classificador que identifica URLs de **phishing** a partir de características extraídas do próprio texto da URL, usando **Python, pandas e scikit-learn**, exposto por uma **API REST com FastAPI**.

Além de dizer se a URL é suspeita, o sistema aponta os **sinais suspeitos** encontrados (ex.: "usa IP no lugar do domínio", "contém palavras típicas de phishing").

## Como funciona

1. **Dados**: [PhiUSIIL Phishing URL Dataset](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) (UCI): ~235 mil URLs, 134.850 legítimas e 100.945 de phishing.
2. **Extração de features** (`src/features.py`): 19 características léxicas, como tamanho da URL, número de subdomínios, presença de IP ou `@`, uso de HTTPS, palavras suspeitas, TLDs abusados, encurtadores e entropia do domínio. Tudo calculado offline, sem acessar a página.
3. **Modelo** (`src/train.py`): Random Forest, com divisão estratificada 80/20 entre treino e teste.
4. **Avaliação**: precisão, recall, F1, matriz de confusão e importância das features.
5. **API** (`src/api.py`): endpoint `POST /predict` que recebe uma URL e devolve a classificação, a probabilidade e os sinais suspeitos encontrados.

## Como rodar

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Baixe o arquivo `PhiUSIIL_Phishing_URL_Dataset.csv` no link acima e coloque em `data/`.

```bash
# Treinar (use --sample 20000 para um teste rápido)
python src/train.py --data data/PhiUSIIL_Phishing_URL_Dataset.csv

# Classificar pela linha de comando
python src/predict.py "http://paypa1-login.verify-account.xyz/signin"

# Subir a API e abrir http://127.0.0.1:8000/docs
uvicorn api:app --app-dir src --reload
```

Exemplo de resposta da API (valores ilustrativos):

```json
{
  "url": "http://paypa1-login.verify-account.xyz/signin",
  "phishing": true,
  "probabilidade_phishing": 0.97,
  "sinais_suspeitos": [
    "Contém palavras típicas de phishing (login, verificar, senha...)",
    "Usa um domínio de topo (TLD) muito abusado em golpes",
    "Não usa HTTPS"
  ]
}
```

## Resultados

_A preencher após o treino com o dataset completo:_

| Métrica | Valor |
|---|---|
| Acurácia | — |
| Precisão (phishing) | — |
| Recall (phishing) | — |
| F1 (phishing) | — |

![Matriz de confusão](reports/confusion_matrix.png)
![Importância das features](reports/feature_importance.png)

## Próximos passos

- [ ] Treinar com o dataset completo e publicar as métricas
- [ ] Comparar com outros modelos (Regressão Logística, XGBoost)
- [ ] Interface em Streamlit para colar uma URL e ver o resultado
- [ ] Integrar ao [Mini-SIEM](https://github.com/arthurgomes1290/mini-siem) para analisar URLs vistas nos logs
- [ ] Dockerfile para subir a API

## Tecnologias

Python · pandas · scikit-learn · FastAPI · matplotlib
