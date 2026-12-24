"""Small HTTP client: retries what is temporary, fails fast on what is not."""

import logging
import time
import urllib.error
import urllib.request

logger = logging.getLogger(__name__)

RETRYABLE_STATUS = {408, 429, 500, 502, 503, 504}


class FetchError(RuntimeError):
    """The request failed and retrying will not help."""


def fetch_text(url: str, attempts: int = 4, base_delay: float = 1.0, timeout: float = 60) -> str:
    """Return the body of `url`, waiting 1, 2, 4... seconds between attempts."""
    request = urllib.request.Request(url, headers={"User-Agent": "spain-freight-flows"})
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            if error.code not in RETRYABLE_STATUS:
                raise FetchError(f"HTTP {error.code} for {url}") from error
            reason = f"HTTP {error.code}"
        except OSError as error:  # URLError, timeouts and dropped connections
            reason = str(error)
        if attempt < attempts:
            delay = base_delay * 2 ** (attempt - 1)
            logger.warning("%s, attempt %d of %d, retrying in %.0fs", reason, attempt, attempts, delay)
            time.sleep(delay)
    raise FetchError(f"{reason} after {attempts} attempts for {url}")
