from __future__ import annotations

import time
from typing import Any
from xml.etree import ElementTree

import requests


class DartApiError(RuntimeError):
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(f"OpenDART 오류 {code}: {message}")


class DartClient:
    BASE_URL = "https://opendart.fss.or.kr/api"

    def __init__(
        self,
        api_key: str,
        *,
        min_interval: float = 0.75,
        timeout: tuple[float, float] = (5.0, 30.0),
        max_retries: int = 2,
        session: requests.Session | None = None,
    ) -> None:
        if not api_key.strip():
            raise ValueError("DART_API_KEY가 필요합니다.")
        if min_interval < 0:
            raise ValueError("요청 간격은 0 이상이어야 합니다.")
        self._api_key = api_key.strip()
        self.min_interval = min_interval
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": "kospi200-auditor-verifier/0.1"})
        self._last_request_at = 0.0

    def _wait_for_slot(self) -> None:
        remaining = self.min_interval - (time.monotonic() - self._last_request_at)
        if remaining > 0:
            time.sleep(remaining)

    def _request(self, endpoint: str, params: dict[str, Any]) -> requests.Response:
        safe_params = dict(params)
        safe_params["crtfc_key"] = self._api_key
        last_error: requests.RequestException | None = None
        for attempt in range(self.max_retries + 1):
            self._wait_for_slot()
            try:
                response = self.session.get(
                    f"{self.BASE_URL}/{endpoint}",
                    params=safe_params,
                    timeout=self.timeout,
                )
                self._last_request_at = time.monotonic()
                if response.status_code >= 500 and attempt < self.max_retries:
                    time.sleep(0.5 * (2**attempt))
                    continue
                response.raise_for_status()
                return response
            except requests.RequestException as exc:
                self._last_request_at = time.monotonic()
                last_error = exc
                if attempt < self.max_retries:
                    time.sleep(0.5 * (2**attempt))
        detail = type(last_error).__name__ if last_error else "UnknownNetworkError"
        raise DartApiError("network_error", f"네트워크 요청 실패: {detail}") from last_error

    def _json(self, endpoint: str, params: dict[str, Any]) -> dict[str, Any]:
        response = self._request(endpoint, params)
        try:
            payload = response.json()
        except ValueError as exc:
            raise DartApiError("invalid_response", "JSON 응답을 해석하지 못했습니다.") from exc
        status = str(payload.get("status", ""))
        if status == "013":
            return {"status": status, "list": []}
        if status != "000":
            raise DartApiError(status or "unknown", str(payload.get("message", "알 수 없는 오류")))
        return payload

    @staticmethod
    def _raise_if_xml_error(content: bytes) -> None:
        if content.startswith(b"PK"):
            return
        try:
            root = ElementTree.fromstring(content)
        except ElementTree.ParseError:
            return
        status = root.findtext("status") or ""
        if status and status != "000":
            raise DartApiError(status, root.findtext("message") or "알 수 없는 오류")

    def download_corp_codes(self) -> bytes:
        content = self._request("corpCode.xml", {}).content
        self._raise_if_xml_error(content)
        return content

    def list_annual_reports(
        self,
        corp_code: str,
        begin_date: str,
        end_date: str,
    ) -> list[dict[str, Any]]:
        payload = self._json(
            "list.json",
            {
                "corp_code": corp_code,
                "bgn_de": begin_date,
                "end_de": end_date,
                "last_reprt_at": "Y",
                "pblntf_ty": "A",
                "pblntf_detail_ty": "A001",
                "sort": "date",
                "sort_mth": "desc",
                "page_count": 100,
            },
        )
        return list(payload.get("list", []))

    def get_auditor_rows(self, corp_code: str, business_year: str) -> list[dict[str, Any]]:
        payload = self._json(
            "accnutAdtorNmNdAdtOpinion.json",
            {
                "corp_code": corp_code,
                "bsns_year": business_year,
                "reprt_code": "11011",
            },
        )
        return list(payload.get("list", []))

    def download_document(self, rcept_no: str) -> bytes:
        content = self._request("document.xml", {"rcept_no": rcept_no}).content
        self._raise_if_xml_error(content)
        return content
