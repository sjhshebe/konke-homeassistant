"""Tests for the Konke switch platform."""

from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_setup_creates_relay_switch_with_cached_state(
    hass,
    config_entry,
    konke_client_patch,
    entity_id_lookup,
) -> None:
    """A relay channel with TurnOn/TurnOff actions becomes a switch entity."""
    config_entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = entity_id_lookup("switch", "konke_home-1_switch_2001")
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == "off"


@pytest.mark.asyncio
async def test_switch_services_send_actions_and_refresh_state(
    hass,
    config_entry,
    konke_client_patch,
    entity_id_lookup,
) -> None:
    """switch.turn_on/turn_off send TurnOn/TurnOff and refresh the state."""
    config_entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = entity_id_lookup("switch", "konke_home-1_switch_2001")
    assert entity_id is not None

    await hass.services.async_call(
        "switch",
        "turn_on",
        {"entity_id": entity_id},
        blocking=True,
    )
    await hass.async_block_till_done()

    assert konke_client_patch.commands[-1] == {
        "home_id": "home-1",
        "user_device_id": "2001",
        "action_name": "TurnOn",
        "extension": None,
        "extra": None,
    }
    assert hass.states.get(entity_id).state == "on"

    await hass.services.async_call(
        "switch",
        "turn_off",
        {"entity_id": entity_id},
        blocking=True,
    )
    await hass.async_block_till_done()

    assert konke_client_patch.commands[-1]["action_name"] == "TurnOff"
    assert hass.states.get(entity_id).state == "off"
