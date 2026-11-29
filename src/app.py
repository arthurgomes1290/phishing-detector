"""Interface visual do detector, pensada para quem não é da área.

Uso:
    streamlit run src/app.py
Depois abra http://localhost:8501 no navegador.
"""

import streamlit as st

from predict import classify

EXEMPLOS = {
    "Golpe típico": "http://paypa1-login.verify-account.xyz/signin",
    "IP no lugar do site": "http://192.168.0.1/banco/atualizar-senha",
    "Site conhecido": "https://www.google.com",
}

st.set_page_config(page_title="Detector de Phishing", page_icon="🎣", layout="centered")

st.title("🎣 Esse link é seguro?")
st.write("Cole abaixo um link que você recebeu por e-mail, SMS ou WhatsApp. "
         "A análise é feita só pelo texto do link: **o site não é aberto**.")


def _usar_exemplo(url: str):
    st.session_state.url = url


st.caption("Ou experimente um exemplo:")
cols = st.columns(len(EXEMPLOS))
for col, (nome, url) in zip(cols, EXEMPLOS.items()):
    col.button(nome, on_click=_usar_exemplo, args=(url,), use_container_width=True)

url = st.text_input("Link", key="url", placeholder="https://exemplo.com/...",
                    label_visibility="collapsed")
st.button("Analisar link", type="primary", use_container_width=True)

if url.strip():
    try:
        r = classify(url)
    except FileNotFoundError as e:
        st.error(str(e))
        st.stop()

    prob = r["probabilidade_phishing"]
    if prob >= 0.85:
        st.error("### 🚨 Provavelmente é golpe\nNão clique, não digite senhas nem dados pessoais.")
    elif prob >= 0.5:
        st.warning("### ⚠️ Cuidado\nO link tem características suspeitas. "
                   "Confirme com quem enviou por outro canal antes de abrir.")
    else:
        st.success("### ✅ Parece seguro\nNenhum sinal forte de golpe foi encontrado.")

    st.progress(prob, text=f"Chance de ser phishing: {prob:.0%}")

    if r["sinais_suspeitos"]:
        st.subheader("Por que achamos isso")
        for sinal in r["sinais_suspeitos"]:
            st.markdown(f"- {sinal}")

st.divider()
st.caption("⚠️ Versão de testes: o resultado é uma estimativa de um modelo de machine learning "
           "e pode errar. Na dúvida, não clique e acesse o site digitando o endereço você mesmo.")
