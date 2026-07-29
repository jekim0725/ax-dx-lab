from __future__ import annotations

import io
import unittest
import zipfile

from kospi200_auditor.auditors import (
    normalize_auditor,
    select_auditor_row,
    verification_status,
)
from kospi200_auditor.document import extract_document_auditor
from kospi200_auditor.models import VerificationStatus
from kospi200_auditor.registry import parse_corp_codes


def corp_code_zip() -> bytes:
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<result>
  <list><corp_code>00126380</corp_code><corp_name>삼성전자</corp_name><stock_code>005930</stock_code></list>
  <list><corp_code>01965324</corp_code><corp_name>삼성에피스홀딩스</corp_name><stock_code>0126Z0</stock_code></list>
</result>"""
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as bundle:
        bundle.writestr("CORPCODE.xml", xml)
    return output.getvalue()


def document_zip(*documents: tuple[str, str]) -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as bundle:
        for name, text in documents:
            bundle.writestr(name, f"<html><body>{text}</body></html>")
    return output.getvalue()


class RegistryTests(unittest.TestCase):
    def test_accepts_numeric_and_alphanumeric_stock_codes(self) -> None:
        companies = parse_corp_codes(corp_code_zip())
        self.assertEqual([item.stock_code for item in companies], ["005930", "0126Z0"])


class AuditorTests(unittest.TestCase):
    def test_normalizes_known_aliases(self) -> None:
        self.assertEqual(normalize_auditor("삼일 PwC 회계법인"), "삼일회계법인")
        self.assertEqual(normalize_auditor("KPMG 삼정회계법인"), "삼정회계법인")

    def test_prefers_exact_settlement_date(self) -> None:
        rows = [
            {"stlm_dt": "2024-12-31", "bsns_year": "전기", "rcept_no": "2", "adtor": "A"},
            {"stlm_dt": "2025-12-31", "bsns_year": "당기", "rcept_no": "1", "adtor": "B"},
        ]
        selected = select_auditor_row(
            rows,
            settlement_date="2025-12-31",
            business_year="2025",
        )
        self.assertEqual(selected["adtor"], "B")

    def test_keeps_mismatch_visible(self) -> None:
        self.assertEqual(
            verification_status("삼정회계법인", "한울회계법인"),
            VerificationStatus.MISMATCH,
        )

    def test_document_parser_returns_single_high_confidence_auditor(self) -> None:
        archive = document_zip(
            ("report.xml", "독립된 감사인의 감사보고서 연결재무제표 삼정회계법인"),
        )
        result = extract_document_auditor(archive)
        self.assertEqual(result.auditor, "삼정회계법인")

    def test_document_parser_refuses_ambiguous_top_candidate(self) -> None:
        archive = document_zip(
            (
                "report.xml",
                "독립된 감사인의 감사보고서 연결재무제표 삼정회계법인 한울회계법인",
            ),
        )
        result = extract_document_auditor(archive)
        self.assertEqual(result.auditor, "")
        self.assertIn("여러 개", result.note)


if __name__ == "__main__":
    unittest.main()
