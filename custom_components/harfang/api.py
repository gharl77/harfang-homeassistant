"""A small client for Harfang's read-only Home Assistant endpoint."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp
from yarl import URL

from .const import PATH, TIMEOUT


class HarfangError(Exception):
    """Harfang could not be read."""


class HarfangAuthError(HarfangError):
    """Harfang refused the token."""


def normalize_url(text: str) -> str | None:
    """Return Harfang's base address, or None when it is not one.

    Accepts what people paste: a trailing slash, or the full endpoint address.
    """
    value = (text or "").strip().rstrip("/")
    if value.endswith(PATH):
        value = value[: -len(PATH)]
    value = value.rstrip("/")
    try:
        url = URL(value)
    except ValueError:
        return None
    if url.scheme not in ("http", "https") or not url.host or url.path not in ("", "/") or url.query_string or url.fragment:
        return None
    # A name and password in the address would be kept in the entry and shown as the device's link.
    if url.user or url.password:
        return None
    return value


class HarfangClient:
    """Reads the summary of one person's day."""

    def __init__(self, session: aiohttp.ClientSession, base: str, token: str) -> None:
        self._session = session
        self._url = f"{base}{PATH}"
        self._token = token

    async def async_get_day(self) -> dict[str, Any]:
        """Return unread counts, today's events and tasks."""
        try:
            async with self._session.get(
                self._url,
                headers={"Authorization": f"Bearer {self._token}", "Accept": "application/json"},
                timeout=aiohttp.ClientTimeout(total=TIMEOUT),
                # A redirect would drop the token on the way (http to https, another name): say so instead.
                allow_redirects=False,
            ) as resp:
                if 300 <= resp.status < 400:
                    raise HarfangError(f"redirected to {resp.headers.get('Location', '?')}: use Harfang's final address")
                if resp.status == 401:
                    raise HarfangAuthError("token refused")
                if resp.status == 404:
                    raise HarfangError("no Home Assistant endpoint (Harfang older than 2026.12.10, local accounts off, or HOME_ASSISTANT=off)")
                if resp.status != 200:
                    raise HarfangError(f"HTTP {resp.status}")
                data = await resp.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise HarfangError(str(err) or type(err).__name__) from err
        except ValueError as err:
            raise HarfangError("not JSON") from err
        if not isinstance(data, dict) or "unread" not in data:
            raise HarfangError("unexpected answer")
        return data
