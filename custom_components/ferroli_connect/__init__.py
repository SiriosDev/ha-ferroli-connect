"""Ferroli Connect integration."""

import logging

import aiohttp
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.typing import ConfigType

from .const import (
    CONFIRM_BOILER_SETPOINTS,
    CONFIRM_WEEKLY_SCHEDULE,
    DOMAIN,
    NUMBER_PLATFORM,
    PLATFORMS,
    get_entry_option,
)
from .device_info import (
    boiler_device_info,
    domestic_hot_water_device_info,
    gateway_device_info,
    heating_device_info,
    secondary_device_info,
    secondary_devices,
)
from .runtime import FerroliRuntime

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register actions independently of config-entry setup."""
    from .services import async_setup_services

    async_setup_services(hass)
    return True


def _legacy_thermostat_child(entry: ConfigEntry) -> dict | None:
    """Return the sole well-formed child eligible for legacy cleanup."""
    device_data = entry.data.get("device")
    if not isinstance(device_data, dict):
        return None
    children = device_data.get("child_devices")
    if not isinstance(children, list) or len(children) != 1:
        return None
    child = children[0]
    if (
        not isinstance(child, dict)
        or not isinstance(child.get("sdid"), str)
        or not child["sdid"]
    ):
        return None
    return child


def _async_remove_legacy_thermostat(hass: HomeAssistant, entry: ConfigEntry) -> None:
    child = _legacy_thermostat_child(entry)
    if child is None:
        _LOGGER.debug(
            "Skipping legacy thermostat cleanup: child metadata is not unique and valid"
        )
        return
    identifier = (DOMAIN, child["sdid"])
    device_registry = dr.async_get(hass)
    candidates = [
        device
        for device in device_registry.devices
        if device.identifiers == {identifier}
    ]
    if len(candidates) != 1:
        _LOGGER.debug(
            "Skipping legacy thermostat cleanup: exact identifier candidates=%d",
            len(candidates),
        )
        return
    device = candidates[0]
    if not (device.name == "Termostato" or device.name_by_user == "Termostato"):
        _LOGGER.debug(
            "Skipping legacy thermostat cleanup: legacy name guard did not match"
        )
        return
    if device.config_entry_id not in (None, entry.entry_id):
        _LOGGER.debug(
            "Skipping legacy thermostat cleanup: device has another config-entry owner"
        )
        return
    entity_registry = er.async_get(hass)
    if any(
        entity.device_id == device.id for entity in entity_registry.entities.values()
    ):
        _LOGGER.debug("Skipping legacy thermostat cleanup: device has linked entities")
        return
    device_registry.async_remove_device(device.id)
    _LOGGER.info(
        "Removed empty legacy Termostato registry device after successful setup"
    )


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    def updated(state):
        async_dispatcher_send(hass, f"{DOMAIN}_{entry.entry_id}_update", state)

    runtime = FerroliRuntime(hass, entry, updated)
    try:
        await runtime.start()
    except PermissionError as err:
        await runtime.close()
        raise ConfigEntryAuthFailed("Ferroli authentication expired") from err
    except (aiohttp.ClientError, TimeoutError, OSError) as err:
        await runtime.close()
        raise ConfigEntryNotReady("Unable to connect to Ferroli services") from err
    except Exception as err:
        await runtime.close()
        _LOGGER.critical(
            "Ferroli integration setup failed unexpectedly (%s)",
            type(err).__name__,
            exc_info=(type(err), err, err.__traceback__),
        )
        raise
    if runtime._api.token != entry.data["token"]:
        hass.config_entries.async_update_entry(
            entry, data={**entry.data, "token": runtime._api.token}
        )
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = runtime
    entry.async_on_unload(entry.add_update_listener(_async_reload_entry))
    try:
        platforms = [*PLATFORMS]
        if get_entry_option(entry, CONFIRM_BOILER_SETPOINTS) or get_entry_option(
            entry, CONFIRM_WEEKLY_SCHEDULE
        ):
            platforms.append(NUMBER_PLATFORM)
        device_registry = dr.async_get(hass)
        device = entry.data["device"]
        device_registry.async_get_or_create(
            config_entry_id=entry.entry_id, **gateway_device_info(device)
        )
        device_registry.async_get_or_create(
            config_entry_id=entry.entry_id,
            **boiler_device_info(hass, device),
        )
        device_registry.async_get_or_create(
            config_entry_id=entry.entry_id,
            **heating_device_info(hass, device),
        )
        device_registry.async_get_or_create(
            config_entry_id=entry.entry_id,
            **domestic_hot_water_device_info(hass, device),
        )
        for child in secondary_devices(device):
            device_registry.async_get_or_create(
                config_entry_id=entry.entry_id,
                **secondary_device_info(hass, device, child),
            )
        if get_entry_option(entry, CONFIRM_WEEKLY_SCHEDULE):
            from .frontend import async_register_frontend

            await async_register_frontend(hass)
        await hass.config_entries.async_forward_entry_setups(entry, platforms)
    except Exception as err:
        hass.data[DOMAIN].pop(entry.entry_id, None)
        await runtime.close()
        _LOGGER.critical(
            "Ferroli integration platform setup failed unexpectedly (%s)",
            type(err).__name__,
            exc_info=(type(err), err, err.__traceback__),
        )
        if not any(
            get_entry_option(active.entry, CONFIRM_WEEKLY_SCHEDULE)
            for active in hass.data[DOMAIN].values()
        ):
            from .frontend import async_remove_frontend

            async_remove_frontend(hass)
        raise
    _async_remove_legacy_thermostat(hass, entry)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    platforms = [*PLATFORMS, NUMBER_PLATFORM]
    unloaded = await hass.config_entries.async_unload_platforms(entry, platforms)
    if unloaded:
        runtime = hass.data[DOMAIN].pop(entry.entry_id, None)
        if runtime:
            await runtime.close()
        if not any(
            get_entry_option(active.entry, CONFIRM_WEEKLY_SCHEDULE)
            for active in hass.data[DOMAIN].values()
        ):
            from .frontend import async_remove_frontend

            async_remove_frontend(hass)
    return unloaded


async def _async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
