from datetime import timedelta

from aiohttp import ClientError, ClientTimeout
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_TOKEN, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_BASE_URL, DOMAIN, UPDATE_INTERVAL

PLATFORMS = [Platform.SENSOR, Platform.CAMERA]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    session = async_get_clientsession(hass)
    base_url = entry.data[CONF_BASE_URL]
    headers = {"Authorization": f"Bearer {entry.data[CONF_TOKEN]}"}

    async def fetch_projects():
        try:
            async with session.get(
                f"{base_url}/api/v1/cloud/projects",
                headers=headers,
                timeout=ClientTimeout(total=20),
            ) as response:
                if response.status == 401:
                    raise ConfigEntryAuthFailed("The Modulus Cloud session token has expired")
                response.raise_for_status()
                payload = await response.json()
        except ConfigEntryAuthFailed:
            raise
        except ClientError as err:
            raise UpdateFailed(f"Could not connect to Modulus Cloud: {err}") from err
        if not isinstance(payload, dict) or not isinstance(payload.get("projects"), list):
            raise UpdateFailed("Modulus Cloud returned an invalid project list")
        return payload

    coordinator = DataUpdateCoordinator(
        hass,
        logger=__import__("logging").getLogger(__name__),
        name="Modulus Cloud",
        update_method=fetch_projects,
        update_interval=UPDATE_INTERVAL,
    )
    try:
        await coordinator.async_config_entry_first_refresh()
    except ConfigEntryAuthFailed:
        raise
    except Exception as err:
        raise ConfigEntryNotReady from err
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    hass.data[DOMAIN].pop(entry.entry_id, None)
    return True
