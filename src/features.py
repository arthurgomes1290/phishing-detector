"""Extração de características (features) léxicas de URLs.

Todas as features são calculadas só a partir do texto da URL, sem acessar
a internet. Assim o modelo funciona offline e responde rápido.
"""

import ipaddress
import math
import re
from collections import Counter
from urllib.parse import urlparse

# Palavras comuns em páginas de phishing (iscas para roubar credenciais)
SUSPICIOUS_WORDS = [
    "login", "signin", "verify", "verificar", "account", "conta", "update",
    "atualizar", "secure", "seguro", "bank", "banco", "confirm", "password",
    "senha", "pagamento", "payment", "wallet", "suporte", "support",
]

# TLDs frequentemente abusados (lista curta e ilustrativa)
SUSPICIOUS_TLDS = {"zip", "xyz", "top", "click", "tk", "ml", "ga", "cf", "gq", "work", "live", "icu"}

# Encurtadores escondem o destino real
SHORTENERS = {"bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "cutt.ly", "rb.gy"}

FEATURE_NAMES = [
    "url_length", "host_length", "path_length", "num_dots", "num_hyphens",
    "num_digits", "digit_ratio", "num_subdomains", "num_special", "has_at",
    "has_ip", "uses_https", "has_port", "num_suspicious_words",
    "suspicious_tld", "is_shortener", "has_double_slash_in_path",
    "num_query_params", "host_entropy",
]

# Features usadas pelo modelo, calculadas só sobre o domínio (sem esquema, "www." e caminho).
# No PhiUSIIL toda URL legítima tem o formato "https://www.site.com", então https, caminho,
# subdomínios e pontos separavam as classes sozinhos: o modelo aprendia o formato, não o golpe.
# As demais features continuam sendo usadas em explain() para justificar o resultado.
MODEL_FEATURES = [
    "host_length", "num_hyphens", "num_digits", "digit_ratio", "has_ip",
    "num_suspicious_words", "suspicious_tld", "is_shortener", "host_entropy",
]


def _normalize(url: str) -> str:
    url = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url
    return url


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _entropy(text: str) -> float:
    if not text:
        return 0.0
    counts = Counter(text)
    total = len(text)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


def extract_features(url: str) -> dict:
    """Recebe uma URL e devolve um dicionário com as features numéricas."""
    raw = url.strip()
    parsed = urlparse(_normalize(raw))
    host = (parsed.hostname or "").lower()
    path = parsed.path or ""
    lower = raw.lower()

    parts = host.split(".") if host else []
    tld = parts[-1] if parts else ""
    digits = sum(ch.isdigit() for ch in raw)

    return {
        "url_length": len(raw),
        "host_length": len(host),
        "path_length": len(path),
        "num_dots": raw.count("."),
        "num_hyphens": raw.count("-"),
        "num_digits": digits,
        "digit_ratio": digits / len(raw) if raw else 0.0,
        "num_subdomains": max(len(parts) - 2, 0),
        "num_special": sum(raw.count(c) for c in "@?=&%_~+"),
        "has_at": int("@" in raw),
        "has_ip": int(_is_ip(host)),
        "uses_https": int(parsed.scheme == "https"),
        "has_port": int(_safe_port(parsed) and parsed.port is not None),
        "num_suspicious_words": sum(w in lower for w in SUSPICIOUS_WORDS),
        "suspicious_tld": int(tld in SUSPICIOUS_TLDS),
        "is_shortener": int(host in SHORTENERS),
        "has_double_slash_in_path": int("//" in path),
        "num_query_params": len([p for p in parsed.query.split("&") if p]),
        "host_entropy": _entropy(host),
    }


def domain_of(url: str) -> str:
    """Domínio da URL em minúsculas, sem esquema, "www.", porta e caminho."""
    host = (urlparse(_normalize(url)).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def model_features(url: str) -> dict:
    """Features que o modelo usa, calculadas só sobre o domínio da URL."""
    feats = extract_features(domain_of(url))
    return {name: feats[name] for name in MODEL_FEATURES}


def _safe_port(parsed) -> bool:
    try:
        parsed.port
        return True
    except ValueError:
        return False


def explain(features: dict) -> list[str]:
    """Regras simples em linguagem natural que justificam o resultado."""
    reasons = []
    if features["has_ip"]:
        reasons.append("Usa um endereço IP no lugar de um domínio")
    if features["has_at"]:
        reasons.append("Contém '@', que pode esconder o domínio real")
    if features["num_subdomains"] >= 3:
        reasons.append(f"Muitos subdomínios ({features['num_subdomains']})")
    if features["num_suspicious_words"] > 0:
        reasons.append("Contém palavras típicas de phishing (login, verificar, senha...)")
    if features["suspicious_tld"]:
        reasons.append("Usa um domínio de topo (TLD) muito abusado em golpes")
    if features["is_shortener"]:
        reasons.append("É um encurtador de link, que esconde o destino")
    if not features["uses_https"]:
        reasons.append("Não usa HTTPS")
    if features["url_length"] > 75:
        reasons.append(f"URL muito longa ({features['url_length']} caracteres)")
    if features["num_hyphens"] >= 3:
        reasons.append("Muitos hífens, comum em domínios que imitam marcas")
    return reasons
