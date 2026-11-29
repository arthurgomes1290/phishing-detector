# 🎣 Detector de Phishing com Machine Learning

> 🚧 **Em desenvolvimento**

Classificador que identifica URLs de **phishing** a partir de características extraídas do próprio texto da URL, usando **Python, pandas e scikit-learn**, exposto por uma **API REST com FastAPI**.

Além de dizer se a URL é suspeita, o sistema aponta os **sinais suspeitos** encontrados (ex.: "usa IP no lugar do domínio", "contém palavras típicas de phishing").

## Como funciona

1. **Dados**: [PhiUSIIL Phishing URL Dataset](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) (UCI): ~235 mil URLs, 134.850 legítimas e 100.945 de phishing.
2. **Extração de features** (`src/features.py`): características léxicas calculadas offline, sem acessar a página. O **modelo usa só o domínio** (tamanho, dígitos, hífens, IP, palavras suspeitas, TLDs abusados, encurtadores e entropia). As demais características (HTTPS, `@`, caminho longo...) servem para **explicar** o resultado ao usuário.
3. **Modelo** (`src/train.py`): Random Forest treinado com um exemplo por domínio, com divisão estratificada 80/20 entre treino e teste.
4. **Avaliação**: precisão, recall, F1, matriz de confusão, importância das features e um teste de sanidade com links reais (`src/sanity_check.py`).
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

# Conferir o modelo com links reais conhecidos
python src/sanity_check.py

# Classificar pela linha de comando
python src/predict.py "http://paypa1-login.verify-account.xyz/signin"

# Interface visual (para qualquer pessoa testar) em http://localhost:8501
streamlit run src/app.py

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

Dataset completo (219.094 domínios únicos), avaliado nos 20% de teste:

| Métrica | Valor |
|---|---|
| Acurácia | 80,2% |
| Precisão (phishing) | 84,2% |
| Recall (phishing) | 59,7% |
| F1 (phishing) | 69,9% |

Teste de sanidade com links reais: **19/20 acertos** (todos os 8 golpes detectados; `g1.globo.com` foi o falso positivo).

> **Por que não 99%?** No PhiUSIIL, toda URL legítima tem o formato `https://www.site.com`: sempre com HTTPS, sempre com `www.` e nunca com caminho. Um modelo treinado com a URL inteira chega a 99,5% de acurácia, mas só porque aprende esse formato: ele marcava como golpe qualquer link com caminho, como `https://pt.wikipedia.org/wiki/Phishing`. Por isso o modelo usa só o domínio. A acurácia é menor, mas reflete o uso real. Detalhes em [HISTORICO.md](HISTORICO.md).

![Matriz de confusão](reports/confusion_matrix.png)
![Importância das features](reports/feature_importance.png)

## Próximos passos

- [x] Treinar com o dataset completo e publicar as métricas
- [ ] Reduzir falsos positivos com uma lista de domínios populares (ex.: Tranco) e melhorar o recall
- [ ] Fazer sinais fortes (`@`, IP, encurtador) aumentarem a nota do modelo
- [ ] Validar a entrada na interface (avisar quando o texto não for um link)
- [ ] Comparar com outros modelos (Regressão Logística, XGBoost)
- [x] Interface em Streamlit para colar uma URL e ver o resultado
- [ ] Integrar ao [Mini-SIEM](https://github.com/arthurgomes1290/mini-siem) para analisar URLs vistas nos logs
- [ ] Dockerfile para subir a API

A lista detalhada de pendências e bugs conhecidos fica em [HISTORICO.md](HISTORICO.md).

## Tecnologias

Python · pandas · scikit-learn · FastAPI · Streamlit · matplotlib
