"""Add Harfang from the UI: its address and a token made in Harfang."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from yarl import URL

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_API_TOKEN, CONF_URL
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .api import HarfangAuthError, HarfangClient, HarfangError, normalize_url
from .const import DOMAIN, LOGGER, TOKEN_RE

# Examples shown under the address field (Home Assistant wants addresses out of the translated texts).
EXAMPLES = {"public": "https://mail.example.com", "local": "http://192.0.2.20:8780"}

URL_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.URL))
TOKEN_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))

USER_SCHEMA = vol.Schema({vol.Required(CONF_URL): URL_SELECTOR, vol.Required(CONF_API_TOKEN): TOKEN_SELECTOR})
TOKEN_SCHEMA = vol.Schema({vol.Required(CONF_API_TOKEN): TOKEN_SELECTOR})


class HarfangConfigFlow(ConfigFlow, domain=DOMAIN):
    """Harfang's address and token, checked before anything is kept."""

    VERSION = 1

    async def _check(self, url: str, token: str) -> dict[str, str]:
        """Read Harfang once; return the form errors."""
        if not TOKEN_RE.match(token):
            return {CONF_API_TOKEN: "invalid_token"}
        try:
            await HarfangClient(async_get_clientsession(self.hass), url, token).async_get_day()
        except HarfangAuthError:
            return {CONF_API_TOKEN: "token_refused"}
        except HarfangError as err:
            LOGGER.debug("Harfang at %s cannot be read: %s", url, err)
            return {"base": "cannot_connect"}
        return {}

    def _read(self, user_input: dict[str, Any]) -> tuple[str | None, str]:
        return normalize_url(user_input.get(CONF_URL, "")), "".join(user_input.get(CONF_API_TOKEN, "").split())

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask for the address and the token."""
        errors: dict[str, str] = {}
        if user_input is not None:
            url, token = self._read(user_input)
            if url is None:
                errors[CONF_URL] = "invalid_url"
            else:
                self._async_abort_entries_match({CONF_URL: url, CONF_API_TOKEN: token})
                errors = await self._check(url, token)
                if not errors:
                    return self.async_create_entry(title=f"Harfang ({URL(url).host})", data={CONF_URL: url, CONF_API_TOKEN: token})
        return self.async_show_form(
            step_id="user",
            description_placeholders=EXAMPLES,
            data_schema=self.add_suggested_values_to_schema(USER_SCHEMA, user_input),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        """The token was replaced or removed in Harfang."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask for the new token."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            _, token = self._read(user_input)
            errors = await self._check(entry.data[CONF_URL], token)
            if not errors:
                return self.async_update_reload_and_abort(entry, data_updates={CONF_API_TOKEN: token})
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=TOKEN_SCHEMA,
            errors=errors,
            description_placeholders={"url": entry.data[CONF_URL]},
        )

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Change the address or the token."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            url, token = self._read(user_input)
            if url is None:
                errors[CONF_URL] = "invalid_url"
            else:
                # The same Harfang with the same token as another entry: that would be the same person twice.
                for other in self._async_current_entries(include_ignore=False):
                    if other.entry_id != entry.entry_id and other.data.get(CONF_URL) == url and other.data.get(CONF_API_TOKEN) == token:
                        return self.async_abort(reason="already_configured")
                errors = await self._check(url, token)
                if not errors:
                    return self.async_update_reload_and_abort(entry, data_updates={CONF_URL: url, CONF_API_TOKEN: token})
        return self.async_show_form(
            step_id="reconfigure",
            description_placeholders=EXAMPLES,
            data_schema=self.add_suggested_values_to_schema(USER_SCHEMA, user_input or {CONF_URL: entry.data[CONF_URL]}),
            errors=errors,
        )
