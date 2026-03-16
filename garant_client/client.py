"""
Garant API v2.1.0 Python client.

Provides a wrapper around the Garant legal database API with rate limiting,
error handling, and typed methods for search, document info, export, and more.

Usage:
    >>> from garant_client import GarantClient
    >>> client = GarantClient()
    >>> results = client.search("44-ФЗ")
    >>> print(results)
"""

import os
import time
import threading
from pathlib import Path
from typing import Optional

import requests
from dotenv import load_dotenv


class GarantAPIError(Exception):
    """Base exception for Garant API errors."""

    def __init__(self, status_code: int, message: str, response: Optional[requests.Response] = None):
        self.status_code = status_code
        self.message = message
        self.response = response
        super().__init__(f"HTTP {status_code}: {message}")


class GarantClient:
    """Client for interacting with the Garant API v2.1.0.

    Reads the API key from ``GarantAPI/.env`` (variable ``APIKEY``),
    sets up a :class:`requests.Session` with proper headers, and
    enforces a rate limit of 20 requests per second.

    Args:
        env_path: Path to the ``.env`` file containing the ``APIKEY``.
                  Defaults to ``GarantAPI/.env`` relative to the project root.
        base_url: API base URL. Defaults to ``https://api.garant.ru``.

    Raises:
        ValueError: If the ``APIKEY`` variable is missing from the env file.

    Example:
        >>> client = GarantClient()
        >>> limits = client.get_limits()
        >>> print(limits)
    """

    # Error messages for known HTTP status codes
    _ERROR_MESSAGES = {
        400: "Bad request — invalid parameters",
        401: "Unauthorized — invalid or missing API key",
        403: "Forbidden — access denied or limit exceeded",
        404: "Not found — resource does not exist",
        423: "Locked — resource is temporarily unavailable",
        429: "Too many requests — rate limit exceeded",
    }

    def __init__(
        self,
        env_path: Optional[str] = None,
        base_url: str = "https://api.garant.ru",
    ) -> None:
        # Resolve .env path
        if env_path is None:
            project_root = Path(__file__).resolve().parent.parent
            env_path = str(project_root / "GarantAPI" / ".env")

        load_dotenv(env_path)
        api_key = os.getenv("APIKEY")
        if not api_key:
            raise ValueError(
                f"APIKEY not found in {env_path}. "
                "Ensure the file exists and contains APIKEY=<your-key>."
            )

        self.base_url = base_url.rstrip("/")

        # Configure session with persistent headers
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        })

        # Rate limiting: max 20 requests/second (sliding window)
        self._rate_limit = 20
        self._request_times: list[float] = []
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _wait_for_rate_limit(self) -> None:
        """Block until a request slot is available (max 20 req/sec)."""
        with self._lock:
            now = time.monotonic()
            # Remove timestamps older than 1 second
            self._request_times = [
                t for t in self._request_times if now - t < 1.0
            ]
            if len(self._request_times) >= self._rate_limit:
                sleep_time = 1.0 - (now - self._request_times[0])
                if sleep_time > 0:
                    time.sleep(sleep_time)
                # Clean up again after sleeping
                now = time.monotonic()
                self._request_times = [
                    t for t in self._request_times if now - t < 1.0
                ]
            self._request_times.append(time.monotonic())

    def _handle_response(self, response: requests.Response) -> dict | list:
        """Check HTTP status and return parsed JSON (dict or list).

        Raises:
            GarantAPIError: For any non-2xx response.
        """
        if response.ok:
            # Some endpoints may return empty body (e.g. 204)
            if response.status_code == 204 or not response.content:
                return {}
            return response.json()

        message = self._ERROR_MESSAGES.get(
            response.status_code,
            f"Unexpected error (HTTP {response.status_code})",
        )
        # Try to extract detail from response body
        try:
            body = response.json()
            if isinstance(body, dict):
                detail = body.get("message") or body.get("error") or ""
                if detail:
                    message = f"{message}: {detail}"
        except (ValueError, KeyError):
            pass

        raise GarantAPIError(response.status_code, message, response)

    def _get(self, path: str, **kwargs) -> dict:
        """Perform a rate-limited GET request."""
        self._wait_for_rate_limit()
        url = f"{self.base_url}{path}"
        resp = self.session.get(url, **kwargs)
        return self._handle_response(resp)

    def _post(self, path: str, json_body: dict, **kwargs) -> dict:
        """Perform a rate-limited POST request."""
        self._wait_for_rate_limit()
        url = f"{self.base_url}{path}"
        resp = self.session.post(url, json=json_body, **kwargs)
        return self._handle_response(resp)

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def search(
        self,
        text: str,
        env: str = "internet",
        sort: int = 0,
        sort_order: int = 0,
        page: int = 1,
        is_query: bool = False,
    ) -> dict:
        """Search the Garant legal database.

        Args:
            text: Search query string. When *is_query* is ``True``, this
                  must use the Garant query language
                  (e.g. ``MorphoText(contract) & Type(decree)``).
            env: Search environment. Defaults to ``"internet"``.
            sort: Sort mode (``0`` = relevance, ``1`` = date, ``2`` = name).
            sort_order: ``0`` for descending, ``1`` for ascending.
            page: Page number (1-based).
            is_query: If ``True``, *text* is treated as a structured query.

        Returns:
            dict: API response with ``totalPages`` (int) and ``documents``
                  (list of dicts with ``topic``, ``name``, ``url``).

        Raises:
            GarantAPIError: On any HTTP error.

        Example:
            >>> client = GarantClient()
            >>> res = client.search("44-ФЗ")
            >>> print(res["totalPages"])
            >>> for doc in res["documents"][:5]:
            ...     print(doc["topic"], doc["name"])

            # Structured query example
            >>> res = client.search(
            ...     "MorphoName(44-ФЗ) & Type(закон)",
            ...     is_query=True,
            ... )
        """
        body = {
            "text": text,
            "env": env,
            "sort": sort,
            "sortOrder": sort_order,
            "page": page,
            "isQuery": is_query,
        }
        return self._post("/v2/search", body)

    def get_document_info(self, topic: int) -> dict:
        """Retrieve metadata for a document by its topic ID.

        Args:
            topic: Numeric topic identifier.

        Returns:
            dict: Document metadata (title, dates, status, etc.).

        Raises:
            GarantAPIError: On any HTTP error (e.g. 404 if topic not found).

        Example:
            >>> client = GarantClient()
            >>> info = client.get_document_info(12345)
            >>> print(info.get("name"))
        """
        return self._get(f"/v2/topic/{topic}")

    def export_html(self, topic: int) -> dict:
        """Export a full document as HTML.

        Args:
            topic: Numeric topic identifier.

        Returns:
            dict: Response containing a ``pages`` array with HTML content.

        Raises:
            GarantAPIError: On any HTTP error.

        Note:
            This method counts towards the monthly export limit (30/month).

        Example:
            >>> client = GarantClient()
            >>> html_data = client.export_html(12345)
            >>> for page in html_data.get("pages", []):
            ...     print(page[:100])
        """
        return self._get(f"/v2/topic/{topic}/html")

    def export_block_html(self, topic: int, entry: int) -> dict:
        """Export a single block (entry) of a document as HTML.

        Args:
            topic: Numeric topic identifier.
            entry: Numeric entry (block) identifier within the document.

        Returns:
            dict: Response containing HTML content for the specified block.

        Raises:
            GarantAPIError: On any HTTP error.

        Note:
            This method counts towards the monthly export limit.

        Example:
            >>> client = GarantClient()
            >>> block = client.export_block_html(12345, 1)
            >>> print(block.get("html"))
        """
        return self._get(f"/v2/topic/{topic}/entry/{entry}/html")

    def get_snippets(
        self,
        topic: int,
        text: Optional[str] = None,
        correspondent: Optional[dict] = None,
    ) -> dict:
        """Get text snippets (entries) for a document.

        Args:
            topic: Numeric topic identifier.
            text: Optional search text to highlight in snippets.
            correspondent: Optional dict with ``topic`` and ``entry`` keys
                           to find related snippets.

        Returns:
            dict: Response containing snippet entries.

        Raises:
            GarantAPIError: On any HTTP error.

        Example:
            >>> client = GarantClient()
            >>> snippets = client.get_snippets(12345, text="контракт")
            >>> for entry in snippets.get("entries", []):
            ...     print(entry.get("text", "")[:80])
        """
        body: dict = {"topic": topic}
        if text is not None:
            body["text"] = text
        if correspondent is not None:
            body["correspondent"] = correspondent
        return self._post("/v2/snippets", body)

    def get_limits(self) -> list:
        """Retrieve current API usage limits and remaining quotas.

        Returns:
            list: A list of dicts, each with ``title``, ``value``, and
                  ``names`` keys describing a limit category and its quota.

        Raises:
            GarantAPIError: On any HTTP error.

        Example:
            >>> client = GarantClient()
            >>> limits = client.get_limits()
            >>> for limit in limits:
            ...     print(f"{limit['title']}: {limit['value']}")
        """
        return self._get("/v2/limits")
