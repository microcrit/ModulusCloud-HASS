from urllib.parse import urlparse

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_TOKEN

from .const import CONF_BASE_URL, DOMAIN


class ModulusCloudConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            base_url = user_input[CONF_BASE_URL].strip().rstrip("/")
            token = user_input[CONF_TOKEN].strip()
            parsed = urlparse(base_url)
            if parsed.scheme not in ("http", "https") or not parsed.netloc or not token:
                errors["base"] = "invalid_connection"
            else:
                await self.async_set_unique_id(parsed.netloc.lower())
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title="Modulus Cloud",
                    data={CONF_BASE_URL: base_url, CONF_TOKEN: token},
                )
        schema = vol.Schema(
            {
                vol.Required(CONF_BASE_URL, default="https://modulus.hellings.cc"): str,
                vol.Required(CONF_TOKEN): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
