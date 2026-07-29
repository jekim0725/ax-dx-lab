from __future__ import annotations

import io
import re
import zipfile
from dataclasses import dataclass

from lxml import etree, html

from .auditors import clean_auditor, normalize_auditor


KNOWN_AUDITORS = (
    "삼일회계법인",
    "삼정회계법인",
    "안진회계법인",
    "한영회계법인",
    "대주회계법인",
    "한울회계법인",
    "서현회계법인",
    "회계법인리안",
    "한길회계법인",
    "태일회계법인",
    "삼화회계법인",
    "상록회계법인",
)


@dataclass(frozen=True, slots=True)
class DocumentAuditor:
    auditor: str
    locator: str
    note: str = ""


def _decode(content: bytes) -> str:
    for encoding in ("utf-8", "euc-kr", "cp949"):
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    return content.decode("utf-8", errors="replace")


def _to_text(content: bytes) -> str:
    source = _decode(content)
    try:
        root = html.fromstring(source)
        text = "\n".join(part.strip() for part in root.itertext() if part.strip())
    except (etree.ParserError, ValueError):
        text = re.sub(r"<[^>]+>", " ", source)
    return re.sub(r"[ \t]+", " ", text)


def _candidate_names(text: str) -> list[str]:
    heading = re.search(r"독립\s*된\s*감사인의\s*감사보고서", text)
    scoped = text[heading.start() : heading.start() + 60000] if heading else text
    names: list[str] = []
    for known in KNOWN_AUDITORS:
        if re.search(r"\s*".join(map(re.escape, known)), scoped, re.IGNORECASE):
            names.append(known)
    generic = re.findall(
        r"([A-Za-z가-힣][A-Za-z가-힣0-9&·]{1,20}"
        r"(?:\s+[A-Za-z][A-Za-z0-9&·]*)?\s*회계법인)",
        scoped,
    )
    stop_words = ("필요한 경우", "다른 회계법인", "외부 회계법인")
    for value in generic:
        cleaned = clean_auditor(value)
        if any(token in cleaned for token in stop_words):
            continue
        if 4 <= len(cleaned) <= 30:
            names.append(cleaned)
    unique: dict[str, str] = {}
    for name in names:
        normalized = normalize_auditor(name)
        if normalized:
            unique.setdefault(normalized, name)
    return list(unique.values())


def extract_document_auditor(archive: bytes) -> DocumentAuditor:
    if not archive.startswith(b"PK"):
        return DocumentAuditor("", "", "원문 응답이 ZIP 형식이 아닙니다.")
    candidates: list[tuple[int, str, list[str]]] = []
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        for member in bundle.infolist():
            if member.is_dir() or not member.filename.lower().endswith((".xml", ".html", ".htm")):
                continue
            if member.file_size > 30 * 1024 * 1024:
                continue
            text = _to_text(bundle.read(member))
            compact = re.sub(r"\s+", "", text)
            score = 0
            if "독립된감사인의감사보고서" in compact:
                score += 100
            if "연결재무제표" in compact:
                score += 20
            if "감사보고서" in compact:
                score += 10
            names = _candidate_names(text)
            if score and names:
                candidates.append((score, member.filename, names))
    if not candidates:
        return DocumentAuditor("", "", "원문에서 감사인을 보수적으로 확정하지 못했습니다.")
    candidates.sort(key=lambda item: item[0], reverse=True)
    top_score = candidates[0][0]
    top = [item for item in candidates if item[0] == top_score]
    normalized_names = {
        normalize_auditor(name)
        for _, _, names in top
        for name in names
        if normalize_auditor(name)
    }
    if len(normalized_names) != 1:
        return DocumentAuditor(
            "",
            " / ".join(item[1] for item in top[:3]),
            "원문 최상위 후보에 감사인이 여러 개 있어 자동 선택하지 않았습니다.",
        )
    selected_normalized = next(iter(normalized_names))
    for _, locator, names in top:
        for name in names:
            if normalize_auditor(name) == selected_normalized:
                return DocumentAuditor(name, locator)
    return DocumentAuditor("", "", "원문 감사인 선택에 실패했습니다.")
