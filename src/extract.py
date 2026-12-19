import json
import random
import shutil
import time
from pathlib import Path
from typing import Iterator

import requests

from src.config import (
    API_BASE_URL,
    BASE_BACKOFF,
    BRONZE_DIR,
    MAX_BACKOFF,
    MAX_RETRIES,
    PER_PAGE,
    REQUEST_TIMEOUT,
    get_logger,
)

logger = get_logger("extract")


def _parse_retry_after(header_value: str | None, fallback: float) -> float:
    if not header_value:
        return fallback
    try:
        return max(0.0, float(header_value))
    except ValueError:
        return fallback


def _backoff_with_jitter(attempt: int) -> float:
    cap = min(MAX_BACKOFF, BASE_BACKOFF * (2 ** attempt))
    return random.uniform(0.5, cap)


def fetch_page_with_retry(
    session: requests.Session,
    day: str,
    page: int,
    per_page: int = PER_PAGE,
    max_retries: int = MAX_RETRIES,
) -> dict:
    params = {"date": day, "page": page, "per_page": per_page}

    for attempt in range(max_retries + 1):
        try:
            logger.info("REQUEST_SENT day=%s page=%s attempt=%s", day, page, attempt + 1)
            resp = session.get(API_BASE_URL, params=params, timeout=REQUEST_TIMEOUT)

            if resp.status_code == 200:
                logger.info("RESPONSE_OK day=%s page=%s status=200", day, page)
                return resp.json()

            if resp.status_code == 429:
                retry_after = _parse_retry_after(
                    resp.headers.get("Retry-After"), _backoff_with_jitter(attempt)
                )
                wait_sec = round(retry_after + random.uniform(0.05, 0.5), 3)
                logger.warning(
                    "HTTP_429 day=%s page=%s attempt=%s retry_after=%s wait_sec=%.3f",
                    day, page, attempt + 1, resp.headers.get("Retry-After"), wait_sec,
                )
            elif resp.status_code in (500, 502, 503, 504):
                wait_sec = round(_backoff_with_jitter(attempt), 3)
                logger.warning(
                    "HTTP_%s day=%s page=%s attempt=%s wait_sec=%.3f",
                    resp.status_code, day, page, attempt + 1, wait_sec,
                )
            else:
                logger.error("HTTP_FATAL day=%s page=%s status=%s", day, page, resp.status_code)
                resp.raise_for_status()

        except requests.RequestException as exc:
            wait_sec = round(_backoff_with_jitter(attempt), 3)
            logger.warning(
                "REQUEST_ERROR day=%s page=%s attempt=%s error=%s wait_sec=%.3f",
                day, page, attempt + 1, type(exc).__name__, wait_sec,
            )

        if attempt == max_retries:
            logger.error("RETRY_EXHAUSTED day=%s page=%s max_retries=%s", day, page, max_retries)
            raise RuntimeError(f"Failed day={day} page={page} after {max_retries + 1} attempts")

        logger.info("RETRY_SLEEP day=%s page=%s sleep_sec=%.3f", day, page, wait_sec)
        time.sleep(wait_sec)

    raise RuntimeError("Unreachable retry state")


def iter_day_pages(day: str, per_page: int = PER_PAGE) -> Iterator[tuple[int, dict]]:
    page = 1
    with requests.Session() as session:
        while True:
            payload = fetch_page_with_retry(session, day=day, page=page, per_page=per_page)
            items = payload.get("items", [])
            if not items:
                logger.info("PAGINATION_END day=%s last_empty_page=%s", day, page)
                break
            yield page, payload
            if len(items) < per_page:
                logger.info("PAGINATION_END day=%s last_partial_page=%s", day, page)
                break
            page += 1


def extract_day(day: str, per_page: int = PER_PAGE) -> Path:
    day_dir = BRONZE_DIR / day
    if day_dir.exists():
        shutil.rmtree(day_dir)
    day_dir.mkdir(parents=True, exist_ok=True)

    saved_pages = 0
    total_records = 0
    for page, payload in iter_day_pages(day, per_page=per_page):
        out_file = day_dir / f"page_{page}.json"
        out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        saved_pages += 1
        total_records += len(payload.get("items", []))

    logger.info(
        "EXTRACT_COMPLETE day=%s pages=%s records=%s path=%s",
        day, saved_pages, total_records, day_dir,
    )
    return day_dir
