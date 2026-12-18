from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ProjectCountSensor(coordinator, entry), StorageUsageSensor(coordinator, entry)])


class ModulusSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Modulus Cloud",
            manufacturer="Modulus",
            configuration_url=entry.data["base_url"],
        )


class ProjectCountSensor(ModulusSensor):
    _attr_name = "Projects"
    _attr_icon = "mdi:folder-multiple-image"

    @property
    def native_value(self):
        return len(self.coordinator.data.get("projects", []))


class StorageUsageSensor(ModulusSensor):
    _attr_name = "Storage used"
    _attr_icon = "mdi:cloud"
    _attr_native_unit_of_measurement = "B"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self):
        return self.coordinator.data.get("usageBytes", 0)

    @property
    def extra_state_attributes(self):
        data = self.coordinator.data
        return {"storage_limit_bytes": data.get("storageLimitBytes"), "project_limit": data.get("projectLimit")}
