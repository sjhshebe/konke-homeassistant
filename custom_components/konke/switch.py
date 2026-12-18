"""Switch platform for Konke Smart."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .capabilities import KonkeCapability
from .command import ACTION_TURN_OFF, ACTION_TURN_ON
from .const import DOMAIN
from .coordinator import KonkeDataUpdateCoordinator
from .entity import KonkeDeviceEntity
from .platform_helpers import (
    device_base_attributes,
    device_ids_for_capability,
    device_name_or_id,
    device_state,
    power_from_state,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Konke relay switch devices from a config entry."""
    coordinator: KonkeDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        KonkeRelaySwitch(coordinator, entry, device_id)
        for device_id in device_ids_for_capability(
            coordinator, entry, KonkeCapability.SWITCH
        )
    )


class KonkeRelaySwitch(KonkeDeviceEntity, SwitchEntity):
    """Representation of a Konke relay channel."""

    _attr_device_class = SwitchDeviceClass.SWITCH

    def __init__(
        self,
        coordinator: KonkeDataUpdateCoordinator,
        entry: ConfigEntry,
        device_id: str,
    ) -> None:
        """Initialize the switch entity."""
        super().__init__(coordinator, entry, device_id)
        self._attr_unique_id = f"{DOMAIN}_{self.konke_home_id}_switch_{device_id}"

    @property
    def name(self) -> str | None:
        """Return the entity name."""
        return device_name_or_id(self.konke_device, self._device_id)

    @property
    def is_on(self) -> bool | None:
        """Return true if the relay is on."""
        device = self.konke_device
        if device is None:
            return None
        return power_from_state(device_state(device), "turnOnOff", "on")

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the relay on."""
        await self.async_control_device(ACTION_TURN_ON)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the relay off."""
        await self.async_control_device(ACTION_TURN_OFF)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return diagnostic attributes for the relay channel."""
        device = self.konke_device
        if device is None:
            return {}
        return device_base_attributes(device)
