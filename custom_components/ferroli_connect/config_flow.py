"""UI setup flow."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from aiohttp import ClientError
from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import FerroliApi
from .const import (
    CONF_DEVICE,
    CONF_ERROR_CODE_MODEL,
    CONFIRM_BOILER_SETPOINTS,
    CONFIRM_CONTROL,
    CONFIRM_WEEKLY_SCHEDULE,
    DEFAULT_ERROR_CODE_MODEL,
    DOMAIN,
    ERROR_CODE_MODEL_NONE,
    get_entry_option,
)
from .error_catalogue import error_code_model_options


class FerroliConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        self._reauth_username = entry_data.get("username", "")
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        errors = {}
        if user_input:
            api = FerroliApi(async_get_clientsession(self.hass))
            try:
                await api.login(user_input["username"], user_input["password"])
                return self.async_update_reload_and_abort(
                    self._get_reauth_entry(),
                    data_updates={
                        "username": user_input["username"],
                        "token": api.token,
                    },
                )
            except (ClientError, TimeoutError, PermissionError, ValueError, KeyError):
                errors["base"] = "invalid_auth"
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required("username", default=self._reauth_username): str,
                    vol.Required("password"): str,
                }
            ),
            errors=errors,
        )

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input:
            api = FerroliApi(async_get_clientsession(self.hass))
            try:
                user = await api.login(user_input["username"], user_input["password"])
                devices = await api.devices()
                rows = devices.get("results", []) if isinstance(devices, dict) else []
                if not rows:
                    errors["base"] = "no_devices"
                else:
                    self._api_data = {
                        "username": user_input["username"],
                        "token": api.token,
                        "user_slug": user["slug"],
                        "devices": rows,
                    }
                    return await self.async_step_device()
            except (ClientError, TimeoutError, PermissionError, ValueError, KeyError):
                errors["base"] = "cannot_connect"
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required("username"): str, vol.Required("password"): str}
            ),
            errors=errors,
        )

    async def async_step_device(self, user_input=None):
        devices = self._api_data["devices"]
        options = {
            str(
                item.get("slug")
            ): f"{item.get('name', 'Ferroli device')} ({item.get('type', 'device')})"
            for item in devices
            if item.get("slug")
        }
        if user_input:
            device = next(
                row
                for row in devices
                if str(row.get("slug")) == user_input[CONF_DEVICE]
            )
            await self.async_set_unique_id(str(device.get("slug")))
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=device.get("name", "Ferroli Connect"),
                data={
                    "username": self._api_data["username"],
                    "token": self._api_data["token"],
                    "user_slug": self._api_data["user_slug"],
                    CONF_DEVICE: device,
                    CONF_ERROR_CODE_MODEL: user_input[CONF_ERROR_CODE_MODEL],
                    CONFIRM_CONTROL: user_input[CONFIRM_CONTROL],
                    CONFIRM_BOILER_SETPOINTS: user_input[CONFIRM_BOILER_SETPOINTS],
                    CONFIRM_WEEKLY_SCHEDULE: user_input[CONFIRM_WEEKLY_SCHEDULE],
                },
            )
        model_options = await self.hass.async_add_executor_job(
            error_code_model_options
        )
        return self.async_show_form(
            step_id="device",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_DEVICE): vol.In(options),
                    vol.Required(
                        CONF_ERROR_CODE_MODEL, default=ERROR_CODE_MODEL_NONE
                    ): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=model_options,
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        )
                    ),
                    vol.Required(CONFIRM_CONTROL, default=False): bool,
                    vol.Required(CONFIRM_BOILER_SETPOINTS, default=False): bool,
                    vol.Required(CONFIRM_WEEKLY_SCHEDULE, default=False): bool,
                }
            ),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return FerroliOptionsFlow()


class FerroliOptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        model_options = await self.hass.async_add_executor_job(
            error_code_model_options
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONFIRM_CONTROL,
                        default=get_entry_option(self.config_entry, CONFIRM_CONTROL),
                    ): bool,
                    vol.Required(
                        CONFIRM_BOILER_SETPOINTS,
                        default=get_entry_option(
                            self.config_entry, CONFIRM_BOILER_SETPOINTS
                        ),
                    ): bool,
                    vol.Required(
                        CONFIRM_WEEKLY_SCHEDULE,
                        default=get_entry_option(
                            self.config_entry, CONFIRM_WEEKLY_SCHEDULE
                        ),
                    ): bool,
                    vol.Required(
                        CONF_ERROR_CODE_MODEL,
                        default=get_entry_option(
                            self.config_entry,
                            CONF_ERROR_CODE_MODEL,
                            DEFAULT_ERROR_CODE_MODEL,
                        ),
                    ): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=model_options,
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        )
                    ),
                }
            ),
        )
