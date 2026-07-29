from __future__ import annotations

import argparse
import csv
import os
from pathlib import Path

from dotenv import load_dotenv

from .client import DartClient
from .models import AuditorResult, Company, VerificationStatus
from .pipeline import collect_auditor
from .registry import CompanyRegistry


OUTPUT_FIELDS = [
    "종목코드",
    "DART고유번호",
    "기업명",
    "사업연도",
    "결산기준일",
    "사업보고서접수번호",
    "감사인_API",
    "API접수번호",
    "감사의견_API",
    "감사인_원문",
    "최종감사인",
    "검증상태",
    "원문위치",
    "공시URL",
    "확인일시",
    "비고",
]


def _read_input(path: Path) -> list[tuple[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    result: list[tuple[str, str]] = []
    for row in rows:
        stock_code = (row.get("종목코드") or row.get("stock_code") or "").strip().upper()
        corp_name = (row.get("기업명") or row.get("corp_name") or "").strip()
        if stock_code:
            result.append((stock_code, corp_name))
    return result


def _read_existing(path: Path) -> dict[str, dict[str, str]]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return {
            row["종목코드"]: row
            for row in csv.DictReader(handle)
            if row.get("종목코드")
        }


def _write_output(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def _failed_result(stock_code: str, corp_name: str, note: str) -> dict[str, str]:
    return AuditorResult(
        stock_code=stock_code,
        corp_code="",
        corp_name=corp_name,
        verification_status=VerificationStatus.NOT_FOUND,
        note=note,
    ).to_row()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="KOSPI 200 감사인을 수집하고 교차검증합니다.")
    parser.add_argument("--input", type=Path, required=True, help="종목코드와 기업명이 있는 CSV")
    parser.add_argument("--output", type=Path, required=True, help="결과 CSV")
    parser.add_argument("--cache-dir", type=Path, default=Path("cache"))
    parser.add_argument("--delay", type=float, default=0.75, help="요청 간 최소 간격(초)")
    parser.add_argument("--resume", action="store_true", help="완료된 기존 결과를 유지")
    parser.add_argument("--api-only", action="store_true", help="원문 교차검증 생략")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    load_dotenv()
    api_key = os.getenv("DART_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("DART_API_KEY 환경변수가 필요합니다.")

    client = DartClient(api_key, min_interval=args.delay)
    registry = CompanyRegistry(client, args.cache_dir / "corp_codes.zip")
    inputs = _read_input(args.input)
    existing = _read_existing(args.output) if args.resume else {}
    rows: list[dict[str, str]] = []

    terminal_statuses = {
        status.value
        for status in (
            VerificationStatus.VERIFIED,
            VerificationStatus.API_ONLY,
            VerificationStatus.DOCUMENT_ONLY,
            VerificationStatus.MISMATCH,
        )
    }
    for index, (stock_code, corp_name) in enumerate(inputs, start=1):
        previous = existing.get(stock_code)
        if (
            previous
            and previous.get("최종감사인")
            and previous.get("검증상태") in terminal_statuses
        ):
            rows.append(previous)
            continue
        print(f"[{index}/{len(inputs)}] {stock_code} {corp_name}")
        try:
            company = registry.find(stock_code, corp_name)
            if company is None:
                row = _failed_result(stock_code, corp_name, "DART 고유번호를 찾지 못했습니다.")
            else:
                row = collect_auditor(
                    client,
                    Company(company.corp_code, corp_name or company.corp_name, company.stock_code),
                    include_document=not args.api_only,
                ).to_row()
        except Exception as exc:  # 한 기업의 실패가 전체 배치를 중단시키지 않도록 기록합니다.
            row = _failed_result(stock_code, corp_name, f"{type(exc).__name__}: {exc}")
        rows.append(row)
        _write_output(args.output, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
