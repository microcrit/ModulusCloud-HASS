from io import BytesIO

from PIL import Image, ImageDraw, ImageFont
from homeassistant.components.camera import Camera
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([LatestProjectsCamera(coordinator, entry)])


class LatestProjectsCamera(CoordinatorEntity, Camera):
    _attr_name = "Latest projects"
    _attr_icon = "mdi:view-grid"
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry):
        CoordinatorEntity.__init__(self, coordinator)
        Camera.__init__(self)
        self._attr_unique_id = f"{entry.entry_id}_latest_projects"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Modulus Cloud",
            manufacturer="Modulus",
            configuration_url=entry.data["base_url"],
        )

    @property
    def is_streaming(self):
        return False

    async def async_camera_image(self, width=None, height=None):
        projects = self.coordinator.data.get("projects", [])[:12]
        image_width = max(480, min(width or 960, 1600))
        columns = 3
        card_width = image_width // columns
        card_height = 144
        rows = max(1, (len(projects) + columns - 1) // columns)
        image = Image.new("RGB", (image_width, 90 + rows * card_height), "#151a24")
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default()
        draw.text((28, 25), "MODULUS CLOUD", fill="#f3f5fa", font=font)
        draw.text((28, 52), f"{len(projects)} recent projects", fill="#aeb8ca", font=font)
        for index, project in enumerate(projects):
            x = (index % columns) * card_width + 14
            y = (index // columns) * card_height + 86
            draw.rounded_rectangle((x, y, x + card_width - 28, y + card_height - 14), radius=10, fill="#222b3a", outline="#39465b", width=2)
            name = str(project.get("name", "Untitled"))[:42].encode("latin-1", "replace").decode("latin-1")
            updated = str(project.get("updatedAt", ""))[:19].replace("T", " ").encode("latin-1", "replace").decode("latin-1")
            draw.text((x + 16, y + 22), name, fill="#f3f5fa", font=font)
            draw.text((x + 16, y + 52), updated or "Date unavailable", fill="#aeb8ca", font=font)
            size = project.get("sizeBytes")
            if isinstance(size, (int, float)):
                draw.text((x + 16, y + 82), f"{size / 1024:.0f} KB", fill="#8fa6cc", font=font)
        output = BytesIO()
        image.save(output, format="JPEG", quality=88)
        return output.getvalue()
