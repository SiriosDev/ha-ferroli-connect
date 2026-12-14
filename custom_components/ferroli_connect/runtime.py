"""Cloud MQTT runtime. Configuration and topic names are validated, never guessed."""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from collections.abc import Callable
from datetime import datetime, timezone

import aiomqtt
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers import device_registry as dr
from homeassistant.util.ssl import client_context

from .api import FerroliApi
from .codec import (
    decode_boiler_telemetry,
    parse_boiler_points,
    parse_thermostat_points,
    query_packet,
    thermostat_manual_temperature_flag,
)
from .const import DOMAIN
from .device_info import boiler_device_info

_LOGGER = logging.getLogger(__name__)
_BOILER_POINT_WRAPPERS = frozenset(
    ("boiler_points", "points", "results", "data", "values")
)
_BOILER_POINT_KEY = re.compile(r"(?:0x)?[0-9a-fA-F]{4}\Z")


# Dormant capture helpers: log the formatted raw_points immediately before parsing.
def _safe_boiler_points_payload(value):
    if isinstance(value, dict):
        safe = {}
        for key, item in value.items():
            if not isinstance(key, str):
                continue
            lowered = key.lower()
            if lowered in _BOILER_POINT_WRAPPERS:
                if isinstance(item, (dict, list)):
                    safe[key] = _safe_boiler_points_payload(item)
            elif _BOILER_POINT_KEY.fullmatch(key):
                flag = lowered.removeprefix("0x")
                if flag != "2024" and isinstance(
                    item, (str, int, float, bool, type(None))
                ):
                    safe[key] = item
        return safe
    if isinstance(value, list):
        return [
            _safe_boiler_points_payload(item)
            for item in value
            if isinstance(item, (dict, list))
        ]
    return {}


def _format_raw_boiler_points_log(payload, phase):
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    pretty_json = json.dumps(
        _safe_boiler_points_payload(payload),
        ensure_ascii=False,
        indent=2,
        sort_keys=True,
    )
    return (
        f"FERROLI_RAW_BOILER_POINTS timestamp={timestamp} phase={phase}\n"
        f"{pretty_json}"
    )


def _render(template: str, product: str, device: str, client_id: str) -> str:
    result = (template.replace("{product_code}", product).replace("{device_code}", device)
              .replace("{app_client_id}", client_id))
    if not result or "{" in result or "}" in result:
        raise ValueError("MQTT topic template has unsupported placeholders")
    return result


class FerroliRuntime:
    def __init__(self, hass, entry, on_update: Callable[[dict], None]) -> None:
        self.hass = hass
        self.entry = entry
        self.on_update = on_update
        self.state: dict = {}
        self._task: asyncio.Task | None = None
        self._stopped = False
        self._message_id = 0
        self._client = None
        self._thermostat_tasks: dict[str, asyncio.Task] = {}
        self._gateway_task: asyncio.Task | None = None
        self._api = FerroliApi(async_get_clientsession(hass), entry.data["token"])
        self._thermostat_control_locks: dict[str, asyncio.Lock] = {}
        self._thermostat_manual_temp_flags: dict[str, int] = {}
        self._boiler_control_lock = asyncio.Lock()
        self._boiler_control_waiter: tuple[str, float, asyncio.Event] | None = None
        self._boiler_task: asyncio.Task | None = None
        self._boiler_info = None
        self._mqtt_water_pressure_seen = False

    async def start(self) -> None:
        await self._api.current_user()
        mqtt_token, config = await self._api.mqtt_config()
        device = self.entry.data["device"]
        if not all(device.get(key) for key in ("product_code", "device_code")):
            raise ValueError("Selected device lacks product_code/device_code")
        topics = config.get("topic", {})
        one = topics.get("1", {})
        two = topics.get("2", {})
        status_tpl, message_tpl, publish_tpl = one.get("DEV_REALT"), one.get("FROM_DEV"), two.get("TO_DEV")
        if not all(isinstance(v, str) and v for v in (status_tpl, message_tpl, publish_tpl)):
            raise ValueError("MQTT config is missing required dynamic topic templates")
        product, code = device["product_code"], device["device_code"]
        mqtt_user = f"{mqtt_token['user_slug']}$of${mqtt_token['app_code']}"
        self._client_id = f"{int(time.time() * 1000)}_{mqtt_user}"
        self._topics = {_render(status_tpl, product, code, self._client_id),
                        _render(message_tpl, product, code, self._client_id)}
        self._publish_topic = _render(publish_tpl, product, code, self._client_id)
        self._broker = {
            "hostname": config["domain"], "port": int(config["ssl_port"]),
            "username": mqtt_user,
            "password": mqtt_token["token"].encode("utf-8"),
            "tls_context": client_context(),
            "identifier": self._client_id,
        }
        children = device.get("child_devices", [])
        if not isinstance(children, list):
            children = []
        if device.get("device_code"):
            for child in children:
                if (not isinstance(child, dict)
                        or not isinstance(child.get("sdid"), str)
                        or not child["sdid"]
                        or child["sdid"] in self._thermostat_tasks):
                    continue
                sdid = child["sdid"]
                self._thermostat_manual_temp_flags[sdid] = (
                    thermostat_manual_temperature_flag(device, child)
                )
                task = asyncio.create_task(
                    self._poll_thermostat(sdid),
                    name=f"ferroli-thermostat-{self.entry.entry_id}-{sdid}",
                )
                task.add_done_callback(self._log_unexpected_task_exit)
                self._thermostat_tasks[sdid] = task
        if device.get("slug"):
            self._boiler_task = asyncio.create_task(
                self._poll_boiler(), name=f"ferroli-boiler-{self.entry.entry_id}")
            self._boiler_task.add_done_callback(self._log_unexpected_task_exit)
            if self.entry.data.get("user_slug"):
                self._gateway_task = asyncio.create_task(
                    self._poll_gateway_metadata(),
                    name=f"ferroli-gateway-{self.entry.entry_id}")
                self._gateway_task.add_done_callback(self._log_unexpected_task_exit)
        self._task = asyncio.create_task(self._listen(), name=f"ferroli-{self.entry.entry_id}")
        self._task.add_done_callback(self._log_unexpected_task_exit)

    @staticmethod
    def _log_unexpected_task_exit(task: asyncio.Task) -> None:
        if task.cancelled():
            return
        error = task.exception()
        if error is not None:
            _LOGGER.error("Ferroli background task stopped unexpectedly (%s)",
                          type(error).__name__)

    async def _listen(self) -> None:
        delay = 1
        while not self._stopped:
            try:
                async with aiomqtt.Client(**self._broker) as client:
                    self._client = client
                    _LOGGER.info("Ferroli MQTT connected")
                    for topic in self._topics:
                        await client.subscribe(topic, qos=2)
                    _LOGGER.info("Ferroli MQTT status subscriptions acknowledged")
                    await client.publish(self._publish_topic,
                                         query_packet(msg_id=self.next_message_id()),
                                         qos=1)
                    _LOGGER.info("Ferroli status query published (packet type 1)")
                    delay = 1
                    async for message in client.messages:
                        payload = bytes(message.payload)
                        packet_type = int.from_bytes(payload[:2], "big") if len(payload) >= 2 else None
                        _LOGGER.debug("Ferroli MQTT packet received: type=%s bytes=%d",
                                      packet_type, len(payload))
                        try:
                            update = await self._record_boiler_packet(payload)
                        except ValueError:
                            _LOGGER.debug("Ignoring unrecognized Ferroli MQTT packet: type=%s bytes=%d",
                                          packet_type, len(payload))
                            continue
                        _LOGGER.debug("Ferroli telemetry decoded: fields=%s", tuple(update))
                        self.on_update(dict(self.state))
                    self._client = None
            except asyncio.CancelledError:
                raise
            except (aiomqtt.MqttError, OSError, TimeoutError) as err:
                self._client = None
                if self._stopped:
                    break
                _LOGGER.warning("Ferroli MQTT connection failed (%s); retrying",
                                type(err).__name__)
                try:
                    renewed, _ = await self._api.mqtt_config()
                    if not all(renewed.get(key) for key in ("token", "user_slug", "app_code")):
                        raise ValueError("MQTT token response is incomplete")
                    self._broker["password"] = renewed["token"].encode("utf-8")
                except Exception:
                    # Keep retrying with the last valid token during transient cloud outages.
                    pass
                await asyncio.sleep(delay)
                delay = min(delay * 2, 60)

    async def _poll_thermostat(self, sdid: str) -> None:
        delay = 1
        while not self._stopped:
            try:
                result = await self._api.thermostat_points(
                    str(self.entry.data["device"]["device_code"]), sdid)
                update = parse_thermostat_points(
                    result, manual_temp_flag=self._thermostat_manual_temp_flags[sdid])
                self._set_thermostat_state(sdid, update)
                self.on_update(dict(self.state))
                delay = 60
            except asyncio.CancelledError:
                raise
            except Exception as err:
                self._set_thermostat_state(sdid, None)
                self.on_update(dict(self.state))
                _LOGGER.warning("Ferroli thermostat poll failed (%s)", type(err).__name__)
                delay = min(max(delay * 2, 2), 60)
            await asyncio.sleep(delay)

    def _set_thermostat_state(self, sdid: str, points: dict | None) -> None:
        thermostats = dict(self.state.get("thermostats", {}))
        if points is None:
            thermostats.pop(sdid, None)
        else:
            thermostats[sdid] = points
        if thermostats:
            self.state["thermostats"] = thermostats
        else:
            self.state.pop("thermostats", None)

    async def _poll_boiler(self) -> None:
        """Periodically read boiler_points as a REST telemetry fallback."""
        slug = str(self.entry.data["device"].get("slug"))
        delay = 60
        while not self._stopped:
            try:
                if self._boiler_info is None:
                    boiler_info = await self._api.boiler_info(slug)
                    if not isinstance(boiler_info, dict):
                        raise ValueError("Boiler info response is not an object")
                    dr.async_get(self.hass).async_get_or_create(
                        config_entry_id=self.entry.entry_id,
                        **boiler_device_info(
                            self.hass, self.entry.data["device"], boiler_info
                        ),
                    )
                    self._boiler_info = boiler_info
                    self.state["boiler_info"] = self._boiler_info
                    self.on_update(dict(self.state))
                raw_points = await self._api.boiler_points(slug)
                update = parse_boiler_points(raw_points)
                if self._mqtt_water_pressure_seen:
                    update.pop("water_pressure", None)
                if update:
                    self.state.update(update)
                    self.on_update(dict(self.state))
                delay = 60
            except asyncio.CancelledError:
                raise
            except Exception as err:
                _LOGGER.warning("Ferroli boiler REST poll failed (%s)", type(err).__name__)
                delay = min(max(delay * 2, 60), 300)
            await asyncio.sleep(delay)

    async def _poll_gateway_metadata(self) -> None:
        """Refresh gateway metadata such as Wi-Fi signal."""
        user_slug = str(self.entry.data["user_slug"])
        device_slug = str(self.entry.data["device"]["slug"])
        delay = 300
        while not self._stopped:
            try:
                metadata = await self._api.gateway_info(user_slug, device_slug)
                if not isinstance(metadata, dict):
                    raise ValueError("Gateway info response is not an object")
                if "wifiSignal" in metadata:
                    self.state["gateway_wifi_signal"] = metadata["wifiSignal"]
                    self.on_update(dict(self.state))
                delay = 300
            except asyncio.CancelledError:
                raise
            except Exception as err:
                _LOGGER.warning(
                    "Ferroli gateway metadata poll failed (%s)", type(err).__name__)
                delay = min(max(delay * 2, 300), 1800)
            await asyncio.sleep(delay)

    async def publish(self, payload: bytes) -> None:
        if self._client is None:
            raise RuntimeError("Ferroli MQTT is not connected")
        await self._client.publish(self._publish_topic, payload, qos=1)

    async def _record_boiler_packet(self, payload: bytes) -> dict:
        """Update telemetry and notify only for a decoded type-3 response."""
        update = decode_boiler_telemetry(payload)
        if "water_pressure" in update:
            self._mqtt_water_pressure_seen = True
        self.state.update(update)
        waiter = self._boiler_control_waiter
        if waiter and update.get(waiter[0]) == waiter[1]:
            waiter[2].set()
        return update

    async def control_boiler_setpoint(self, payload: bytes, *, state_key: str,
                                      expected_value: float) -> None:
        """Publish a boiler target and require the matching MQTT telemetry echo."""
        async with self._boiler_control_lock:
            event = asyncio.Event()
            self._boiler_control_waiter = (state_key, expected_value, event)
            try:
                for attempt in range(3):
                    if attempt:
                        await asyncio.sleep(1)
                    await self.publish(payload)
                    try:
                        await asyncio.wait_for(event.wait(), timeout=1)
                        return
                    except TimeoutError:
                        continue
                self.state.pop(state_key, None)
                self.on_update(dict(self.state))
                raise RuntimeError("Ferroli setpoint write was not confirmed by telemetry")
            finally:
                self._boiler_control_waiter = None

    async def control_thermostat(self, payload: bytes, *, expected_mode: int,
                                 sdid: str | None = None,
                                 expected_temperature: float | None = None,
                                 expected_temperature_key: str =
                                 "room_manual_target_temperature",
                                 before_payload: bytes | None = None,
                                 expected_override_active: bool | None = None) -> None:
        """Publish a command sequence, then require REST readback without optimistic state."""
        manual_temp_flags = getattr(self, "_thermostat_manual_temp_flags", {})
        if sdid is None:
            sdid = getattr(self, "_thermostat_sdid", None)
            if sdid is None and len(manual_temp_flags) == 1:
                sdid = next(iter(manual_temp_flags))
        if not sdid:
            raise RuntimeError("A thermostat child device is required")
        locks = getattr(self, "_thermostat_control_locks", None)
        if locks is None:
            lock = self._thermostat_control_lock
        else:
            lock = locks.setdefault(sdid, asyncio.Lock())
        manual_temp_flag = manual_temp_flags.get(
            sdid, getattr(self, "_thermostat_manual_temp_flag", None))
        if manual_temp_flag is None:
            raise RuntimeError("Thermostat firmware profile is unavailable")
        async with lock:
            if before_payload is not None:
                if expected_override_active is not True:
                    raise ValueError("Override activation requires an active-state readback")
                await self.publish(before_payload)
                override_confirmed = False
                for attempt in range(3):
                    if attempt:
                        await asyncio.sleep(1)
                    points = parse_thermostat_points(
                        await self._api.thermostat_points(
                            str(self.entry.data["device"]["device_code"]),
                            sdid),
                        manual_temp_flag=manual_temp_flag)
                    if (points.get("room_mode") == expected_mode and
                            points.get("room_override_active") is True):
                        override_confirmed = True
                        break
                if not override_confirmed:
                    raise RuntimeError(
                        "Thermostat override activation was published but readback "
                        "did not confirm it")
            await self.publish(payload)
            last_readback = {}
            for attempt in range(3):
                if attempt:
                    await asyncio.sleep(1)
                points = parse_thermostat_points(
                    await self._api.thermostat_points(
                        str(self.entry.data["device"]["device_code"]), sdid),
                    manual_temp_flag=manual_temp_flag)
                last_readback = {
                    "room_mode": points.get("room_mode"),
                    expected_temperature_key: points.get(expected_temperature_key),
                    "room_override_active": points.get("room_override_active"),
                }
                confirmed = points.get("room_mode") == expected_mode
                if expected_temperature is not None:
                    confirmed = (confirmed and points.get(expected_temperature_key) ==
                                 expected_temperature)
                if expected_override_active is not None:
                    confirmed = (confirmed and points.get("room_override_active") ==
                                 expected_override_active)
                if confirmed:
                    self._set_thermostat_state(sdid, points)
                    self.on_update(dict(self.state))
                    return
            raise RuntimeError(
                "Thermostat command was published but readback did not confirm it "
                f"(expected mode={expected_mode}, "
                f"{expected_temperature_key}={expected_temperature}, "
                f"override_active={expected_override_active}; "
                f"latest readback={last_readback})")

    def next_message_id(self) -> int:
        self._message_id = self._message_id % 255 + 1
        return self._message_id

    async def close(self) -> None:
        self._stopped = True
        if self._task:
            self._task.cancel()
            await asyncio.gather(self._task, return_exceptions=True)
        for task in self._thermostat_tasks.values():
            task.cancel()
        if self._thermostat_tasks:
            await asyncio.gather(*self._thermostat_tasks.values(), return_exceptions=True)
        if self._boiler_task:
            self._boiler_task.cancel()
            await asyncio.gather(self._boiler_task, return_exceptions=True)
        if self._gateway_task:
            self._gateway_task.cancel()
            await asyncio.gather(self._gateway_task, return_exceptions=True)
        self._client = None
