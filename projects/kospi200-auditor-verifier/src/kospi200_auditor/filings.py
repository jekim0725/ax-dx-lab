from __future__ import annotations

import calendar
import re
from datetime import date, datetime
from typing import Any

from .client import DartClient
from .models import Company, Filing


def parse_report_period(report_name: str) -> str:
    match = re.search(r"\((\d{4})[.\-/](\d{1,2})(?:[.\-/](\d{1,2}))?\)", report_name)
    if not match:
        return ""
    year, month = int(match.group(1)), int(match.group(2))
    day = int(match.group(3)) if match.group(3) else calendar.monthrange(year, month)[1]
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return ""


def _receipt_date(value: str) -> str:
    try:
        return datetime.strptime(value, "%Y%m%d").date().isoformat()
    except ValueError:
        return ""


def select_latest_annual_report(rows: list[dict[str, Any]]) -> Filing | None:
    filings: list[Filing] = []
    for row in rows:
        report_name = str(row.get("report_nm", "")).strip()
        compact = re.sub(r"\s+", "", report_name)
        rcept_no = str(row.get("rcept_no", "")).strip()
        if not rcept_no or "사업보고서" not in compact:
            continue
        if "분기보고서" in compact or "반기보고서" in compact:
            continue
        filings.append(
            Filing(
                rcept_no=rcept_no,
                report_name=report_name,
                report_period_end=parse_report_period(report_name),
                rcept_date=_receipt_date(str(row.get("rcept_dt", ""))),
                source_url=f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={rcept_no}",
            )
        )
    if not filings:
        return None
    return max(
        filings,
        key=lambda item: (
            item.report_period_end or item.rcept_date,
            item.rcept_date,
            item.rcept_no,
        ),
    )


def find_latest_annual_report(
    client: DartClient,
    company: Company,
    *,
    today: date | None = None,
) -> Filing | None:
    current = today or date.today()
    rows = client.list_annual_reports(
        company.corp_code,
        f"{current.year - 3}0101",
        current.strftime("%Y%m%d"),
    )
    if not rows:
        rows = client.list_annual_reports(
            company.corp_code,
            f"{current.year - 10}0101",
            current.strftime("%Y%m%d"),
        )
    return select_latest_annual_report(rows)
