from __future__ import annotations

import re
from typing import Any

from .models import VerificationStatus


ALIASES = {
    "삼일pwc회계법인": "삼일회계법인",
    "삼일pwc": "삼일회계법인",
    "pwc삼일회계법인": "삼일회계법인",
    "kpmg삼정회계법인": "삼정회계법인",
    "삼정kpmg회계법인": "삼정회계법인",
    "딜로이트안진회계법인": "안진회계법인",
    "안진딜로이트회계법인": "안진회계법인",
    "ey한영회계법인": "한영회계법인",
    "한영ey회계법인": "한영회계법인",
}


def clean_auditor(value: str) -> str:
    cleaned = value.strip()
    if cleaned in {"", "-"}:
        return ""
    return re.sub(r"\s+", " ", cleaned)


def normalize_auditor(value: str) -> str:
    normalized = clean_auditor(value).casefold()
    for token in ("주식회사", "(주)", "㈜"):
        normalized = normalized.replace(token, "")
    normalized = re.sub(r"[^0-9a-z가-힣]", "", normalized)
    return ALIASES.get(normalized, normalized)


def select_auditor_row(
    rows: list[dict[str, Any]],
    *,
    settlement_date: str,
    business_year: str,
) -> dict[str, Any] | None:
    if not rows:
        return None
    exact_date = [
        row
        for row in rows
        if str(row.get("stlm_dt", "")).replace(".", "-").strip() == settlement_date
    ]
    candidates = exact_date
    if not candidates:
        candidates = [
            row
            for row in rows
            if str(row.get("bsns_year", "")).strip() in {business_year, "당기"}
        ]
    if not candidates:
        candidates = rows
    return max(candidates, key=lambda row: str(row.get("rcept_no", "")))


def verification_status(api_auditor: str, document_auditor: str) -> VerificationStatus:
    api = normalize_auditor(api_auditor)
    document = normalize_auditor(document_auditor)
    if api and document:
        return VerificationStatus.VERIFIED if api == document else VerificationStatus.MISMATCH
    if api:
        return VerificationStatus.API_ONLY
    if document:
        return VerificationStatus.DOCUMENT_ONLY
    return VerificationStatus.NOT_FOUND
