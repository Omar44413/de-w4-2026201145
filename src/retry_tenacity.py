import requests
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential_jitter

from src.config import API_BASE_URL, MAX_RETRIES, REQUEST_TIMEOUT


class TransientAPIError(Exception):
    pass


@retry(
    stop=stop_after_attempt(MAX_RETRIES + 1),
    wait=wait_exponential_jitter(initial=1, max=30),
    retry=retry_if_exception_type((TransientAPIError, requests.RequestException)),
    reraise=True,
)
def fetch_with_tenacity(day: str, page: int = 1, per_page: int = 20) -> dict:
    resp = requests.get(
        API_BASE_URL,
        params={"date": day, "page": page, "per_page": per_page},
        timeout=REQUEST_TIMEOUT,
    )
    if resp.status_code in (429, 500, 502, 503, 504):
        raise TransientAPIError(f"Transient HTTP {resp.status_code}")
    resp.raise_for_status()
    return resp.json()
