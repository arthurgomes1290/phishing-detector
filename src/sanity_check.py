"""Teste de sanidade: confere o modelo com links reais cujo resultado já sabemos.

As métricas do train.py usam o próprio PhiUSIIL, que tem vieses. Esta lista mostra
como o modelo se sai com links do dia a dia. Rode depois de cada treino:
    python src/sanity_check.py
"""

from predict import classify

LEGITIMAS = [
    "https://github.com/anthropics/claude-code/issues",
    "https://pt.wikipedia.org/wiki/Phishing",
    "https://mail.google.com/mail/u/0/#inbox",
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://www.gov.br/receitafederal/pt-br",
    "https://www.itau.com.br/conta-corrente",
    "https://stackoverflow.com/questions/231767",
    "https://g1.globo.com/economia/",
    "https://www.mercadolivre.com.br/ofertas",
    "https://nubank.com.br/",
    "https://www.magazineluiza.com.br/",
    "https://www.caixa.gov.br/voce/fgts",
]

PHISHING = [
    "http://paypa1-login.verify-account.xyz/signin",
    "http://192.168.0.1/banco/atualizar-senha",
    "https://itau-atualizacao-cadastral.com/login",
    "https://seguranca-nubank-app.top/",
    "https://caixa-fgts-saque.liberado-agora.click/",
    "https://secure-login-apple-id.verify-user8823.com",
    "http://bit.ly/3xYz",
    "https://correios-taxa-pendente-2026.icu/rastreio",
]


def main():
    acertos = 0
    for esperado, urls in (("legítima", LEGITIMAS), ("phishing", PHISHING)):
        print(f"\nEsperado: {esperado}")
        for url in urls:
            r = classify(url)
            ok = r["phishing"] == (esperado == "phishing")
            acertos += ok
            print(f"  {'✅' if ok else '❌'} {r['probabilidade_phishing']:4.0%}  {url}")
    total = len(LEGITIMAS) + len(PHISHING)
    print(f"\nAcertos: {acertos}/{total}")


if __name__ == "__main__":
    main()
