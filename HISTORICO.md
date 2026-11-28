# Histórico do projeto

Registro do que foi feito, dos resultados e das decisões tomadas, da entrada mais recente para a mais antiga.
Cada entrada lista o que mudou, os resultados obtidos e os próximos passos.

---

## 2026-11-28: Primeiro treino com o dataset completo

### O que foi feito
- Criei o ambiente virtual `.venv` e instalei as dependências do `requirements.txt` (scikit-learn 1.9.1).
- Coloquei o `PhiUSIIL_Phishing_URL_Dataset.csv` em `data/`. O arquivo não é versionado, por causa do `.gitignore`.
- Fiz um teste rápido com `--sample 20000`: acurácia de 99,5%.
- Treinei com o dataset completo: 235.370 URLs (42,7% de phishing), em cerca de 27 segundos.
- Artefatos gerados (não versionados):
  - `models/model.joblib`
  - `reports/confusion_matrix.png`, `reports/feature_importance.png`, `reports/metrics.json`

Comando usado:
```bash
source .venv/bin/activate
python src/train.py --data data/PhiUSIIL_Phishing_URL_Dataset.csv
```

### Resultados no conjunto de teste (20%, 47.074 URLs)
| Métrica | Valor |
|---|---|
| Acurácia | 99,5% |
| Precisão (phishing) | 99,7% |
| Recall (phishing) | 99,2% |
| F1 (phishing) | 99,4% |

Features mais importantes: `uses_https` (0,424), `path_length` (0,250), `digit_ratio` (0,084), `num_digits` (0,069), `url_length` (0,056).

### Problema encontrado: o modelo aprendeu um atalho
O modelo erra URLs legítimas que têm caminho depois do domínio:

| URL | Resultado |
|---|---|
| `http://paypa1-login.verify-account.xyz/signin` | 100% phishing ✅ |
| `https://www.google.com` | 0% phishing ✅ |
| `https://github.com/anthropics/claude-code/issues` | 100% phishing ❌ |
| `https://pt.wikipedia.org/wiki/Phishing` | 100% phishing ❌ |

**Causa provável:** no PhiUSIIL, quase todas as URLs legítimas são páginas iniciais (`https://www.site.com`), enquanto as de phishing costumam ter caminho. O modelo aprendeu "tem caminho, é phishing", e por isso os 99,5% não valem para URLs reais.

**Decisão:** não colocar esses números no README até corrigir o problema.

### Próximos passos
- [ ] Remover ou ajustar as features que vazam essa diferença (`path_length`, `url_length`), ou calcular as features só a partir do domínio.
- [ ] Avaliar uma fonte extra de URLs legítimas com caminho (por exemplo, Tranco ou Common Crawl).
- [ ] Criar um teste de sanidade com uma lista fixa de URLs legítimas e de phishing conhecidas, rodado depois de cada treino.
- [ ] Preencher a tabela de resultados do README com números confiáveis.

---

## 2026-11-28: Versão inicial (commits `0258466` e `b39d6c9`)

- Estrutura inicial do projeto:
  - `src/features.py`: 19 features léxicas extraídas da URL.
  - `src/train.py`: Random Forest com divisão estratificada 80/20.
  - `src/predict.py`: classificação pela linha de comando.
  - `src/api.py`: API FastAPI com o endpoint `POST /predict`.
- Os arquivos saíram da subpasta `phishing-detector/` e foram para a raiz do repositório.
