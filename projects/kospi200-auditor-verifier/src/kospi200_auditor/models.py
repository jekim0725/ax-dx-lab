from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class VerificationStatus(StrEnum):
    VERIFIED = "verified"
    API_ONLY = "api_only"
    DOCUMENT_ONLY = "document_only"
    MISMATCH = "mismatch"
    NOT_FOUND = "not_found"


@dataclass(frozen=True, slots=True)
class Company:
    corp_code: str
    corp_name: str
    stock_code: str


@dataclass(frozen=True, slots=True)
class Filing:
    rcept_no: str
    report_name: str
    report_period_end: str
    rcept_date: str
    source_url: str


@dataclass(slots=True)
class AuditorResult:
    stock_code: str
    corp_code: str
    corp_name: str
    business_year: str = ""
    settlement_date: str = ""
    filing_rcept_no: str = ""
    api_auditor: str = ""
    api_rcept_no: str = ""
    api_opinion: str = ""
    document_auditor: str = ""
    final_auditor: str = ""
    verification_status: VerificationStatus = VerificationStatus.NOT_FOUND
    document_locator: str = ""
    disclosure_url: str = ""
    checked_at: str = ""
    note: str = ""

    def to_row(self) -> dict[str, str]:
        return {
            "종목코드": self.stock_code,
            "DART고유번호": self.corp_code,
            "기업명": self.corp_name,
            "사업연도": self.business_year,
            "결산기준일": self.settlement_date,
            "사업보고서접수번호": self.filing_rcept_no,
            "감사인_API": self.api_auditor,
            "API접수번호": self.api_rcept_no,
            "감사의견_API": self.api_opinion,
            "감사인_원문": self.document_auditor,
            "최종감사인": self.final_auditor,
            "검증상태": self.verification_status.value,
            "원문위치": self.document_locator,
            "공시URL": self.disclosure_url,
            "확인일시": self.checked_at,
            "비고": self.note,
        }
