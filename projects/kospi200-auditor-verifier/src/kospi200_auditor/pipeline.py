from __future__ import annotations

from datetime import datetime

from .auditors import clean_auditor, select_auditor_row, verification_status
from .client import DartClient
from .document import DocumentAuditor, extract_document_auditor
from .filings import find_latest_annual_report
from .models import AuditorResult, Company


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def collect_auditor(
    client: DartClient,
    company: Company,
    *,
    include_document: bool = True,
) -> AuditorResult:
    result = AuditorResult(
        stock_code=company.stock_code,
        corp_code=company.corp_code,
        corp_name=company.corp_name,
        checked_at=_now(),
    )
    filing = find_latest_annual_report(client, company)
    if filing is None:
        result.note = "최신 사업보고서를 찾지 못했습니다."
        return result

    result.filing_rcept_no = filing.rcept_no
    result.settlement_date = filing.report_period_end
    result.business_year = filing.report_period_end[:4]
    result.disclosure_url = filing.source_url
    if not result.business_year:
        result.note = "사업보고서의 사업연도를 확인하지 못했습니다."
        return result

    rows = client.get_auditor_rows(company.corp_code, result.business_year)
    api_row = select_auditor_row(
        rows,
        settlement_date=result.settlement_date,
        business_year=result.business_year,
    )
    if api_row is not None:
        result.api_auditor = clean_auditor(str(api_row.get("adtor", "")))
        result.api_rcept_no = str(api_row.get("rcept_no", "")).strip()
        result.api_opinion = str(api_row.get("adt_opinion", "")).strip()

    document = DocumentAuditor("", "")
    if include_document:
        document = extract_document_auditor(client.download_document(filing.rcept_no))
        result.document_auditor = clean_auditor(document.auditor)
        result.document_locator = document.locator

    result.verification_status = verification_status(
        result.api_auditor,
        result.document_auditor,
    )
    result.final_auditor = result.api_auditor or result.document_auditor
    result.note = document.note
    if result.verification_status.value == "mismatch":
        mismatch_note = (
            f"감사인 불일치: API={result.api_auditor}, "
            f"원문={result.document_auditor}"
        )
        result.note = f"{result.note}; {mismatch_note}".strip("; ")
    return result
