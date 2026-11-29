# Histórico do projeto

Registro do que foi feito, dos resultados e das decisões tomadas, da entrada mais recente para a mais antiga.
Cada entrada lista o que mudou, os resultados obtidos e os próximos passos.

## 📌 Pendências em aberto

Lista única do que falta fazer. Ao resolver um item, marque como feito aqui e registre a mudança numa nova entrada.

### Bugs encontrados nos testes da interface (2026-11-29)
- [ ] **Texto que não é link é classificado.** Digitar `abc` mostra 🔴 99% de golpe. A interface deveria validar a entrada e responder "isso não parece um link".
- [ ] **"Não usa HTTPS" aparece quando a pessoa só omite o esquema.** Para `google.com`, o leigo vê esse sinal só porque não digitou `https://`. O sinal deveria aparecer só quando a URL começar explicitamente com `http://`.
- [ ] **Golpe com `@` passa como seguro.** `http://user@evil.com/login` fica com 🟢 15%, porque o modelo só vê o domínio `evil.com`. Sinais fortes (`@`, IP, encurtador) deveriam aumentar a nota, por exemplo com uma regra que combine o modelo com esses sinais.

### Melhorias no modelo
- [ ] **Falsos positivos em domínios com dígitos:** `g1.globo.com` (76%), `4devs.com.br` (62%), `123milhas.com` (57%). Solução proposta: lista de domínios populares (ex.: Tranco top 10k), reconhecidos como confiáveis.
- [ ] **Recall baixo (59,7%):** cerca de 40% dos domínios de phishing do teste passam. Avaliar uma fonte extra de URLs legítimas com caminho, para voltar a usar as features de caminho.
- [ ] Comparar com outros modelos (Regressão Logística, XGBoost).

### Outras
- [ ] Integrar ao Mini-SIEM.
- [ ] Dockerfile para subir a API.

---

## 2026-11-29: Rodada de testes na interface

Roteiro de testes manuais no Streamlit, com os resultados conferidos no modelo atual:

| Grupo | Links | Resultado |
|---|---|---|
| Legítimos | Netflix, Banco do Brasil, WhatsApp Web, Instagram, Google Drive, Amazon | ✅ todos 🟢 (22% a 31%) |
| Golpes típicos no Brasil | Netflix falso, Bradesco `.xyz`, Receita `.top`, Pix `.click`, PayPal com marca no subdomínio, IP com `/caixa/login.php`, encurtador | ✅ todos 🔴 (90% a 100%) |
| Espaços antes e depois do link | `   https://www.google.com   ` | ✅ 🟢 24% |
| Domínios com dígitos | `4devs.com.br`, `123milhas.com` | ⚠️ 🟡 falsos positivos (62% e 57%) |
| Entradas problemáticas | `abc`, `google.com`, `http://user@evil.com/login` | ❌ bugs, listados nas pendências acima |

---

## 2026-11-29: Correção do atalho (o modelo passa a usar só o domínio)

### Motivo
Testando a interface, um site normal apareceu como golpe. Ao investigar o dataset, o viés se mostrou maior do que o esperado:

| Nas URLs do PhiUSIIL | Legítimas | Phishing |
|---|---|---|
| Usa `https` | 100% | 49% |
| Começa com `www.` | 100% | 42% |
| Tem caminho depois do domínio | 0% | 27% |

Ou seja, toda URL legítima tem o formato `https://www.site.com`.

### O que foi feito
- **`src/features.py`:**
  - nova lista `MODEL_FEATURES`, com 9 features calculadas só sobre o domínio, sem esquema, `www.` e caminho;
  - novas funções `domain_of()` e `model_features()`;
  - as 19 features originais continuam sendo usadas em `explain()`, para mostrar os sinais suspeitos.
- **`src/train.py`:** remove duplicatas por domínio (219.094 domínios únicos) e treina com `MODEL_FEATURES`.
- **`src/predict.py`:** usa `model_features()` para o modelo e `extract_features()` para a explicação.
- **Novo `src/sanity_check.py`:** 12 links legítimos reais e 8 links de golpe típicos, para rodar depois de cada treino.
- **`src/app.py`:** as faixas passaram a ser: verde abaixo de 50%, amarelo de 50% a 85% e vermelho a partir de 85%. Com as faixas antigas (30% e 70%), as legítimas, que ficam entre 26% e 38%, apareciam em amarelo.
- **README:** resultados preenchidos, explicação do viés e novos próximos passos.

### Experimentos
| Versão | Acurácia | Recall (phishing) | Teste de sanidade |
|---|---|---|---|
| URL inteira, 19 features (antes) | 99,5% | 99,2% | errava todas as legítimas com caminho |
| Só o domínio, 11 features | 81,4% | 64,9% | `g1.globo.com` com 100% e `mail.google.com` com 53% (subdomínios ainda vazavam) |
| **Só o domínio, 9 features (sem `num_subdomains` e `num_dots`)** | **80,2%** | **59,7%** | **19/20** |

Features mais importantes agora: `host_length`, `num_digits`, `digit_ratio`, `host_entropy` e `suspicious_tld`.

### Limitações conhecidas
- `g1.globo.com` aparece com 76% de chance de phishing, provavelmente por causa do dígito no domínio.
- O recall de 59,7% é baixo: cerca de 40% dos domínios de phishing do teste passam. Muitos golpes usam domínios de aparência comum (`*.firebaseapp.com`, IPFS), que só se distinguem pelo caminho, e o caminho não pode ser usado com este dataset.

### Próximos passos
- [ ] Lista de domínios populares (ex.: Tranco top 10k) para reduzir falsos positivos.
- [ ] Fonte extra de URLs legítimas com caminho, para poder voltar a usar as features de caminho.
- [ ] Comparar com outros modelos (Regressão Logística, XGBoost).

---

## 2026-11-29: Interface visual em Streamlit

### O que foi feito
- Criei `src/app.py`, uma interface no navegador pensada para quem não é da área:
  - campo para colar o link e botões com exemplos prontos;
  - resultado em três níveis, com cor e orientação do que fazer:
    - 🚨 **Provavelmente é golpe:** chance de phishing de 70% ou mais;
    - ⚠️ **Cuidado:** de 30% a 70%;
    - ✅ **Parece seguro:** menos de 30%;
  - barra com a chance de phishing e a lista "Por que achamos isso", com os sinais suspeitos;
  - aviso de que é uma versão de testes e pode errar.
- A interface reaproveita o `classify()` de `src/predict.py`, então o resultado é o mesmo da linha de comando e da API.
- Adicionei `streamlit>=1.35` ao `requirements.txt` (versão instalada: 1.67.0).
- No README, incluí o comando `streamlit run src/app.py` e marquei o item da interface como feito.
- Testei com o `AppTest` do Streamlit: o exemplo de golpe aparece em vermelho com 3 sinais, `https://www.google.com` aparece em verde, sem erros.

### Observação
A interface usa o modelo atual, que ainda tem o atalho descrito na entrada de 2026-11-28. Links legítimos com caminho, como os da Wikipédia, ainda aparecem como golpe. Ela serve para acompanhar visualmente se a correção funcionou.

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
- [x] Remover ou ajustar as features que vazam essa diferença (`path_length`, `url_length`), ou calcular as features só a partir do domínio.
- [ ] Avaliar uma fonte extra de URLs legítimas com caminho (por exemplo, Tranco ou Common Crawl).
- [x] Criar um teste de sanidade com uma lista fixa de URLs legítimas e de phishing conhecidas, rodado depois de cada treino.
- [x] Preencher a tabela de resultados do README com números confiáveis.

---

## 2026-11-28: Versão inicial (commits `0258466` e `b39d6c9`)

- Estrutura inicial do projeto:
  - `src/features.py`: 19 features léxicas extraídas da URL.
  - `src/train.py`: Random Forest com divisão estratificada 80/20.
  - `src/predict.py`: classificação pela linha de comando.
  - `src/api.py`: API FastAPI com o endpoint `POST /predict`.
- Os arquivos saíram da subpasta `phishing-detector/` e foram para a raiz do repositório.
