from __future__ import annotations

import ipaddress
import socket
import ssl
from dataclasses import dataclass
from datetime import UTC, datetime
from difflib import SequenceMatcher
from typing import Iterable
from urllib.parse import urlparse

from .util import normalize_host


@dataclass(frozen=True)
class RiskFeature:
    name: str
    value: str
    contribution: int
    explanation: str


@dataclass(frozen=True)
class RiskAnalysis:
    url: str
    host: str
    score: int
    tier: str
    features: tuple[RiskFeature, ...]


def analyze_url(url: str, protected_domains: Iterable[str] = (), include_network: bool = True) -> RiskAnalysis:
    normalized_url = _ensure_url(url)
    parsed = urlparse(normalized_url)
    host = normalize_host(parsed.hostname or "")
    features: list[RiskFeature] = []

    if parsed.scheme != "https":
        features.append(RiskFeature("scheme", parsed.scheme or "missing", 35, "Connection is not HTTPS."))
    else:
        features.append(RiskFeature("scheme", "https", -8, "HTTPS is present."))

    if _is_ip_literal(host):
        features.append(RiskFeature("host_type", "ip-address", 20, "Login page uses an IP address instead of a domain."))

    features.extend(_lexical_features(host))
    similarity = _domain_similarity_feature(host, protected_domains)
    if similarity is not None:
        features.append(similarity)

    if include_network and parsed.scheme == "https" and host and not _is_ip_literal(host):
        features.extend(_tls_features(host))

    score = max(0, min(100, 10 + sum(feature.contribution for feature in features)))
    return RiskAnalysis(
        url=normalized_url,
        host=host,
        score=score,
        tier=_tier(score),
        features=tuple(features),
    )


def _ensure_url(url: str) -> str:
    text = url.strip()
    if not text:
        raise ValueError("URL is required")
    if "://" not in text:
        text = "https://" + text
    return text


def _tier(score: int) -> str:
    if score >= 75:
        return "Critical"
    if score >= 50:
        return "High"
    if score >= 25:
        return "Medium"
    return "Low"


def _is_ip_literal(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _lexical_features(host: str) -> list[RiskFeature]:
    features: list[RiskFeature] = []
    if not host:
        features.append(RiskFeature("host", "missing", 35, "URL does not contain a valid host."))
        return features

    if "xn--" in host:
        features.append(RiskFeature("punycode", "present", 25, "Punycode can indicate an internationalized look-alike domain."))

    labels = host.split(".")
    registered = ".".join(labels[-2:]) if len(labels) >= 2 else host
    hyphens = registered.count("-")
    digits = sum(char.isdigit() for char in registered)

    if len(registered) > 35:
        features.append(RiskFeature("domain_length", str(len(registered)), 12, "Registered domain is unusually long."))
    elif len(registered) > 25:
        features.append(RiskFeature("domain_length", str(len(registered)), 6, "Registered domain is moderately long."))

    if hyphens >= 2:
        features.append(RiskFeature("hyphen_count", str(hyphens), 8, "Registered domain contains multiple hyphens."))
    if digits >= 2:
        features.append(RiskFeature("digit_count", str(digits), 8, "Registered domain contains multiple digits."))
    elif digits == 1:
        features.append(RiskFeature("digit_count", "1", 4, "Registered domain contains a digit."))

    subdomain_count = max(0, len(labels) - 2)
    if subdomain_count >= 3:
        features.append(RiskFeature("subdomain_depth", str(subdomain_count), 10, "URL has deep subdomain nesting."))

    return features


def _domain_similarity_feature(host: str, protected_domains: Iterable[str]) -> RiskFeature | None:
    if not host:
        return None
    host_registered = _registered_domain(host)
    best_domain = ""
    best_score = 0.0
    best_distance = 999
    for domain in protected_domains:
        normalized = normalize_host(domain)
        protected_registered = _registered_domain(normalized)
        if not protected_registered or host_registered == protected_registered:
            continue
        ratio = SequenceMatcher(None, host_registered, protected_registered).ratio()
        distance = _levenshtein(host_registered, protected_registered)
        if ratio > best_score or (ratio == best_score and distance < best_distance):
            best_domain = protected_registered
            best_score = ratio
            best_distance = distance
    if not best_domain:
        return None
    if best_distance <= 2 or best_score >= 0.86:
        return RiskFeature(
            "protected_domain_similarity",
            f"{best_domain} similarity={best_score:.2f} distance={best_distance}",
            35,
            "Domain is very similar to a domain already stored in the vault.",
        )
    if best_score >= 0.76:
        return RiskFeature(
            "protected_domain_similarity",
            f"{best_domain} similarity={best_score:.2f} distance={best_distance}",
            18,
            "Domain is moderately similar to a domain already stored in the vault.",
        )
    return None


def _registered_domain(host: str) -> str:
    labels = normalize_host(host).split(".")
    if len(labels) <= 2:
        return normalize_host(host)
    return ".".join(labels[-2:])


def _levenshtein(left: str, right: str) -> int:
    if left == right:
        return 0
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for i, left_char in enumerate(left, 1):
        current = [i]
        for j, right_char in enumerate(right, 1):
            insert = current[j - 1] + 1
            delete = previous[j] + 1
            replace = previous[j - 1] + (left_char != right_char)
            current.append(min(insert, delete, replace))
        previous = current
    return previous[-1]


def _tls_features(host: str) -> list[RiskFeature]:
    features: list[RiskFeature] = []
    try:
        cert = _fetch_certificate(host)
    except ssl.SSLCertVerificationError as exc:
        return [RiskFeature("tls_verification", "failed", 28, f"TLS verification failed: {exc.verify_message}.")]
    except OSError as exc:
        return [RiskFeature("tls_connection", "unavailable", 5, f"TLS certificate could not be checked: {exc.__class__.__name__}.")]

    now = datetime.now(UTC)
    not_before = _parse_cert_time(cert.get("notBefore", ""))
    not_after = _parse_cert_time(cert.get("notAfter", ""))

    if not_after:
        days_left = (not_after - now).days
        if days_left < 0:
            features.append(RiskFeature("certificate_expiry", str(days_left), 30, "TLS certificate is expired."))
        elif days_left < 14:
            features.append(RiskFeature("certificate_expiry", str(days_left), 10, "TLS certificate expires soon."))
        else:
            features.append(RiskFeature("certificate_expiry", str(days_left), -4, "TLS certificate is currently valid."))

    if not_before:
        age_days = (now - not_before).days
        if age_days < 14:
            features.append(RiskFeature("certificate_age", str(age_days), 15, "TLS certificate was issued very recently."))
        elif age_days < 45:
            features.append(RiskFeature("certificate_age", str(age_days), 6, "TLS certificate is relatively new."))

    return features


def _fetch_certificate(host: str) -> dict[str, object]:
    context = ssl.create_default_context()
    with socket.create_connection((host, 443), timeout=4.0) as sock:
        with context.wrap_socket(sock, server_hostname=host) as tls_sock:
            return tls_sock.getpeercert()


def _parse_cert_time(value: str) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.strptime(value, "%b %d %H:%M:%S %Y %Z")
    except ValueError:
        return None
    return parsed.replace(tzinfo=UTC)
