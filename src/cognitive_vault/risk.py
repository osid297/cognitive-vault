"""Transparent local site-risk assessment."""

from __future__ import annotations

import ipaddress
import math
import socket
import ssl
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Iterable
from urllib.parse import urlparse

from .models import RiskAssessment, RiskFeature
from .vault import normalize_url


FEATURE_WEIGHTS = {
    "no_https": 1.40,
    "ip_literal": 1.30,
    "punycode": 1.15,
    "digit_ratio": 0.70,
    "hyphen_density": 0.55,
    "subdomain_depth": 0.60,
    "suspicious_tld": 0.90,
    "login_keyword": 0.40,
    "typosquat_similarity": 3.20,
    "brand_in_subdomain": 1.70,
    "tls_unavailable": 0.75,
    "cert_too_new": 0.70,
    "cert_expires_soon": 0.60,
    "cert_invalid": 1.60,
}

FEATURE_LABELS = {
    "no_https": "Connection is not HTTPS",
    "ip_literal": "Host is an IP address",
    "punycode": "Internationalized punycode hostname",
    "digit_ratio": "Unusual number of digits",
    "hyphen_density": "Many hyphens in hostname",
    "subdomain_depth": "Deep subdomain chain",
    "suspicious_tld": "High-abuse or unusual top-level domain",
    "login_keyword": "Credential-related keyword in URL",
    "typosquat_similarity": "Looks similar to a protected domain",
    "brand_in_subdomain": "Protected brand appears in subdomain",
    "tls_unavailable": "TLS evidence was unavailable",
    "cert_too_new": "Certificate appears very new",
    "cert_expires_soon": "Certificate expires soon",
    "cert_invalid": "TLS certificate validation failed",
}

SUSPICIOUS_TLDS = {"zip", "mov", "top", "xyz", "click", "work", "quest", "country", "gq"}
LOGIN_KEYWORDS = {"login", "signin", "verify", "secure", "account", "update", "wallet", "password"}
INTERCEPT = -1.65


def sigmoid(value: float) -> float:
    return 1 / (1 + math.exp(-value))


def registered_domain(hostname: str) -> str:
    labels = hostname.lower().strip(".").split(".")
    if len(labels) <= 2:
        return hostname.lower().strip(".")
    return ".".join(labels[-2:])


def edit_distance(a: str, b: str) -> int:
    if a == b:
        return 0
    previous = list(range(len(b) + 1))
    for i, char_a in enumerate(a, start=1):
        current = [i]
        for j, char_b in enumerate(b, start=1):
            insert = current[j - 1] + 1
            delete = previous[j] + 1
            replace = previous[j - 1] + (char_a != char_b)
            current.append(min(insert, delete, replace))
        previous = current
    return previous[-1]


def similarity(a: str, b: str) -> float:
    longer = max(len(a), len(b))
    if longer == 0:
        return 0.0
    return 1 - edit_distance(a, b) / longer


def is_ip_literal(hostname: str) -> bool:
    try:
        ipaddress.ip_address(hostname)
        return True
    except ValueError:
        return False


def is_loopback_host(hostname: str) -> bool:
    if hostname in {"localhost", "localhost.localdomain"}:
        return True
    try:
        return ipaddress.ip_address(hostname).is_loopback
    except ValueError:
        return False


def collect_tls_features(hostname: str, timeout: float = 2.0) -> tuple[dict[str, float], dict[str, str]]:
    """Collect small TLS signals without sending credentials or page content."""
    values = {
        "tls_unavailable": 0.0,
        "cert_too_new": 0.0,
        "cert_expires_soon": 0.0,
        "cert_invalid": 0.0,
    }
    evidence: dict[str, str] = {}
    context = ssl.create_default_context()
    try:
        with socket.create_connection((hostname, 443), timeout=timeout) as raw_socket:
            with context.wrap_socket(raw_socket, server_hostname=hostname) as tls_socket:
                cert = tls_socket.getpeercert()
    except Exception as exc:  # TLS failures are signal, not application failures.
        values["tls_unavailable"] = 1.0
        values["cert_invalid"] = 1.0 if isinstance(exc, ssl.SSLError) else 0.0
        evidence["tls_unavailable"] = f"TLS check failed: {type(exc).__name__}"
        evidence["cert_invalid"] = "The certificate chain or hostname could not be validated."
        return values, evidence

    now = datetime.now(UTC)
    not_before = _parse_cert_time(cert.get("notBefore"))
    not_after = _parse_cert_time(cert.get("notAfter"))
    if not_before:
        age_days = max(0, (now - not_before).days)
        if age_days < 14:
            values["cert_too_new"] = 1.0
            evidence["cert_too_new"] = f"Certificate age is about {age_days} days."
    if not_after:
        days_left = (not_after - now).days
        if days_left < 14:
            values["cert_expires_soon"] = 1.0
            evidence["cert_expires_soon"] = f"Certificate expires in about {days_left} days."
    return values, evidence


def _parse_cert_time(value: str | None) -> datetime | None:
    if not value:
        return None
    parsed = parsedate_to_datetime(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def assess_url(
    url: str,
    protected_domains: Iterable[str] | None = None,
    *,
    live_tls: bool = False,
) -> RiskAssessment:
    normalized = normalize_url(url)
    parsed = urlparse(normalized)
    hostname = (parsed.hostname or "").lower().strip(".")
    root = registered_domain(hostname)
    loopback_host = is_loopback_host(hostname)
    protected = [registered_domain(domain) for domain in (protected_domains or []) if domain]
    path_text = f"{hostname} {parsed.path} {parsed.query}".lower()

    raw_values: dict[str, float] = {}
    evidence: dict[str, str] = {}
    raw_values["no_https"] = 0.0 if parsed.scheme == "https" or loopback_host else 1.0
    evidence["no_https"] = "Loopback development host." if loopback_host else f"Scheme is {parsed.scheme or 'missing'}."
    raw_values["ip_literal"] = 0.0 if loopback_host else 1.0 if is_ip_literal(hostname) else 0.0
    raw_values["punycode"] = 1.0 if "xn--" in hostname else 0.0
    digit_count = 0 if loopback_host else sum(char.isdigit() for char in hostname)
    raw_values["digit_ratio"] = 0.0 if loopback_host else min(1.0, (digit_count / max(1, len(hostname))) * 4)
    evidence["digit_ratio"] = f"{digit_count} digits in hostname."
    hyphen_count = hostname.count("-")
    raw_values["hyphen_density"] = min(1.0, hyphen_count / 3)
    evidence["hyphen_density"] = f"{hyphen_count} hyphen characters."
    label_count = len([part for part in hostname.split(".") if part])
    raw_values["subdomain_depth"] = 0.0 if loopback_host else min(1.0, max(0, label_count - 2) / 3)
    evidence["subdomain_depth"] = "Loopback development host." if loopback_host else f"{max(0, label_count - 2)} subdomain levels before the registered domain."
    tld = hostname.rsplit(".", 1)[-1] if "." in hostname else ""
    raw_values["suspicious_tld"] = 0.0 if loopback_host else 1.0 if tld in SUSPICIOUS_TLDS else 0.0
    evidence["suspicious_tld"] = f"Top-level domain is .{tld}."
    keyword_hits = sorted(keyword for keyword in LOGIN_KEYWORDS if keyword in path_text)
    raw_values["login_keyword"] = 1.0 if keyword_hits else 0.0
    evidence["login_keyword"] = "Keyword hits: " + (", ".join(keyword_hits) if keyword_hits else "none")

    best_similarity = 0.0
    best_domain = ""
    brand_subdomain = 0.0
    for domain in protected:
        if root == domain or hostname.endswith("." + domain):
            continue
        score = similarity(root.replace(".", ""), domain.replace(".", ""))
        if score > best_similarity:
            best_similarity = score
            best_domain = domain
        brand_token = domain.split(".")[0]
        if brand_token and brand_token in hostname and root != domain:
            brand_subdomain = 1.0
    raw_values["typosquat_similarity"] = max(0.0, min(1.0, (best_similarity - 0.78) / 0.22))
    evidence["typosquat_similarity"] = (
        f"Closest protected domain: {best_domain} ({best_similarity:.2f} similarity)."
        if best_domain
        else "No protected-domain similarity hit."
    )
    raw_values["brand_in_subdomain"] = brand_subdomain
    evidence["brand_in_subdomain"] = "A protected brand token appears away from the registered domain."

    if live_tls and parsed.scheme == "https" and not is_ip_literal(hostname):
        tls_values, tls_evidence = collect_tls_features(hostname)
        raw_values.update(tls_values)
        evidence.update(tls_evidence)
    else:
        raw_values.update(
            {
                "tls_unavailable": 0.0,
                "cert_too_new": 0.0,
                "cert_expires_soon": 0.0,
                "cert_invalid": 0.0,
            }
        )
        evidence["tls_unavailable"] = "Live TLS collection disabled for this analysis."

    features: list[RiskFeature] = []
    logit = INTERCEPT
    for key, weight in FEATURE_WEIGHTS.items():
        value = raw_values.get(key, 0.0)
        contribution = value * weight
        logit += contribution
        features.append(
            RiskFeature(
                key=key,
                label=FEATURE_LABELS[key],
                value=round(value, 4),
                weight=weight,
                contribution=round(contribution, 4),
                evidence=evidence.get(key, ""),
            )
        )
    score = sigmoid(logit)
    tier = _tier_for(score)
    explanation = [
        f"{feature.label}: {feature.evidence}"
        for feature in sorted(features, key=lambda item: item.contribution, reverse=True)
        if feature.contribution > 0.05
    ][:5]
    if not explanation:
        explanation = ["No strong local risk signal was found."]
    return RiskAssessment(
        url=normalized,
        hostname=hostname,
        score=round(score, 4),
        tier=tier,
        features=features,
        explanation=explanation,
    )


def _tier_for(score: float) -> str:
    if score < 0.25:
        return "Low"
    if score < 0.50:
        return "Medium"
    if score < 0.75:
        return "High"
    return "Critical"
