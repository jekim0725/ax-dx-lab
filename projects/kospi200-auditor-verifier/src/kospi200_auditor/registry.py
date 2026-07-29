from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from .client import DartClient
from .models import Company


STOCK_CODE_PATTERN = re.compile(r"[0-9A-Z]{6}")


def normalize_company_name(value: str) -> str:
    normalized = value.casefold().strip()
    for token in ("주식회사", "(주)", "㈜"):
        normalized = normalized.replace(token, "")
    return re.sub(r"\s+", "", normalized)


def parse_corp_codes(archive: bytes) -> list[Company]:
    if not archive.startswith(b"PK"):
        raise ValueError("corpCode.xml 응답이 ZIP 형식이 아닙니다.")
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        members = [item for item in bundle.infolist() if item.filename.lower().endswith(".xml")]
        if not members:
            raise ValueError("회사 고유번호 XML을 찾지 못했습니다.")
        xml_bytes = bundle.read(members[0])
    root = ElementTree.fromstring(xml_bytes)
    companies: list[Company] = []
    for node in root.findall("list"):
        stock_code = (node.findtext("stock_code") or "").strip().upper()
        if not STOCK_CODE_PATTERN.fullmatch(stock_code):
            continue
        companies.append(
            Company(
                corp_code=(node.findtext("corp_code") or "").strip(),
                corp_name=(node.findtext("corp_name") or "").strip(),
                stock_code=stock_code,
            )
        )
    return companies


class CompanyRegistry:
    def __init__(self, client: DartClient, cache_path: Path) -> None:
        self.client = client
        self.cache_path = cache_path
        self._companies: list[Company] | None = None

    def load(self) -> list[Company]:
        if self._companies is not None:
            return self._companies
        if self.cache_path.exists():
            archive = self.cache_path.read_bytes()
        else:
            archive = self.client.download_corp_codes()
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self.cache_path.write_bytes(archive)
        self._companies = parse_corp_codes(archive)
        return self._companies

    def find(self, stock_code: str, corp_name: str = "") -> Company | None:
        code = stock_code.strip().upper()
        companies = self.load()
        by_code = next((company for company in companies if company.stock_code == code), None)
        if by_code is not None:
            return by_code
        normalized_name = normalize_company_name(corp_name)
        if not normalized_name:
            return None
        return next(
            (
                company
                for company in companies
                if normalize_company_name(company.corp_name) == normalized_name
            ),
            None,
        )
