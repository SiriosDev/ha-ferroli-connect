"""Cloud MQTT runtime."""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Callable
from datetime import datetime, timezone

import aiohttp
import aiomqtt
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util.ssl import client_context

from .api import FerroliApi
from .codec import (
    decode_boiler_telemetry,
    parse_boiler_points,
    parse_thermostat_points,
    parse_thermostat_program_points,
    parse_thermostat_program_response,
    query_packet,
    thermostat_manual_temperature_flag,
    thermostat_program_command,
    thermostat_program_query,
    thermostat_program_temperatures_command,
)
from .const import CONFIRM_WEEKLY_SCHEDULE, DOMAIN, get_entry_option
from .device_info import boiler_device_info

_LOGGER = logging.getLogger(__name__)

BOILER_TELEMETRY_TIMEOUT = 15 * 60
BOILER_STATE_KEYS = (
    "relay_open",
    "target_temperature",
    "heating_water_target_temperature",
    "current_temperature",
    "dhw_current_temperature",
    "dhw_target_temperature",
    "heating_modulation",
    "heating_active",
)


def _render(template: str, product: str, device: str, client_id: str) -> str:
    result = (
        template.replace("{product_code}", product)
        .replace("{device_code}", device)
        .replace("{app_client_id}", client_id)
    )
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
        self._last_boiler_packet = None
        self._watchdog_task: asyncio.Task | None = None
        self._mqtt_ready = asyncio.Event()
        self._thermostat_tasks: dict[str, asyncio.Task] = {}
        self._thermostat_poll_locks: dict[str, asyncio.Lock] = {}
        self._thermostat_program_locks: dict[str, asyncio.Lock] = {}
        self._thermostat_programs: dict[str, dict[int, list[int]]] = {}
        self._thermostat_program_slot_programs: dict[str, dict[int, list[int]]] = {}
        self._thermostat_program_readback: dict[str, dict[int, list[int]]] = {}
        self._thermostat_rest_programs: dict[str, dict[int, list[int]]] = {}
        self._thermostat_program_read_waiter: tuple[str, int, asyncio.Future] | None = (
            None
        )
        self._thermostat_program_read_lock = asyncio.Lock()
        self._thermostat_program_temperatures: dict[str, list[float | None]] = {}
        self._thermostat_program_temperature_readback: dict[
            str, list[float | None]
        ] = {}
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
        status_tpl, message_tpl, publish_tpl = (
            one.get("DEV_REALT"),
            one.get("FROM_DEV"),
            two.get("TO_DEV"),
        )
        if not all(
            isinstance(v, str) and v for v in (status_tpl, message_tpl, publish_tpl)
        ):
            raise ValueError("MQTT config is missing required dynamic topic templates")
        product, code = device["product_code"], device["device_code"]
        mqtt_user = f"{mqtt_token['user_slug']}$of${mqtt_token['app_code']}"
        self._client_id = f"{int(time.time() * 1000)}_{mqtt_user}"
        self._topics = {
            _render(status_tpl, product, code, self._client_id),
            _render(message_tpl, product, code, self._client_id),
        }
        self._publish_topic = _render(publish_tpl, product, code, self._client_id)
        self._broker = {
            "hostname": config["domain"],
            "port": int(config["ssl_port"]),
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
                if (
                    not isinstance(child, dict)
                    or not isinstance(child.get("sdid"), str)
                    or not child["sdid"]
                    or child["sdid"] in self._thermostat_tasks
                ):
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
                self._poll_boiler(), name=f"ferroli-boiler-{self.entry.entry_id}"
            )
            self._boiler_task.add_done_callback(self._log_unexpected_task_exit)
            if self.entry.data.get("user_slug"):
                self._gateway_task = asyncio.create_task(
                    self._poll_gateway_metadata(),
                    name=f"ferroli-gateway-{self.entry.entry_id}",
                )
                self._gateway_task.add_done_callback(self._log_unexpected_task_exit)
        self._task = asyncio.create_task(
            self._listen(), name=f"ferroli-{self.entry.entry_id}"
        )
        self._task.add_done_callback(self._log_unexpected_task_exit)
        self._watchdog_task = asyncio.create_task(
            self._watch_boiler_telemetry(),
            name=f"ferroli-watchdog-{self.entry.entry_id}",
        )

    @staticmethod
    def _log_unexpected_task_exit(task: asyncio.Task) -> None:
        if task.cancelled():
            return
        error = task.exception()
        if error is not None:
            _LOGGER.critical(
                "Ferroli background task stopped unexpectedly (%s)",
                type(error).__name__,
                exc_info=(type(error), error, error.__traceback__),
            )

    async def _listen(self) -> None:
        delay = 1
        while not self._stopped:
            try:
                async with aiomqtt.Client(**self._broker) as client:
                    self._client = client
                    self._last_boiler_packet = time.monotonic()
                    _LOGGER.info("Ferroli MQTT connected")
                    for topic in self._topics:
                        await client.subscribe(topic, qos=2)
                    _LOGGER.info("Ferroli MQTT status subscriptions acknowledged")
                    await client.publish(
                        self._publish_topic,
                        query_packet(msg_id=self.next_message_id()),
                        qos=1,
                    )
                    _LOGGER.info("Ferroli status query published (packet type 1)")
                    self._mqtt_ready.set()
                    delay = 1
                    async for message in client.messages:
                        payload = bytes(message.payload)
                        packet_type = (
                            int.from_bytes(payload[:2], "big")
                            if len(payload) >= 2
                            else None
                        )
                        _LOGGER.debug(
                            "Ferroli MQTT packet received: type=%s bytes=%d",
                            packet_type,
                            len(payload),
                        )
                        self._record_thermostat_program_response(payload)
                        try:
                            update = await self._record_boiler_packet(payload)
                        except ValueError:
                            _LOGGER.debug(
                                "Ignoring unrecognized Ferroli MQTT packet: type=%s bytes=%d",
                                packet_type,
                                len(payload),
                            )
                            continue
                        self._last_boiler_packet = time.monotonic()
                        _LOGGER.debug(
                            "Ferroli telemetry decoded: fields=%s", tuple(update)
                        )
                        self.on_update(dict(self.state))
                    self._client = None
                    self._mqtt_ready.clear()
            except asyncio.CancelledError:
                raise
            except (aiomqtt.MqttError, OSError, TimeoutError) as err:
                self._client = None
                self._mqtt_ready.clear()
                if self._stopped:
                    break
                _LOGGER.warning(
                    "Ferroli MQTT connection failed (%s); retrying", type(err).__name__
                )
                try:
                    renewed, _ = await self._api.mqtt_config()
                    if not all(
                        renewed.get(key) for key in ("token", "user_slug", "app_code")
                    ):
                        raise ValueError("MQTT token response is incomplete")
                    self._broker["password"] = renewed["token"].encode("utf-8")
                except (
                    aiohttp.ClientError,
                    TimeoutError,
                    OSError,
                    ValueError,
                    KeyError,
                ) as renewal_err:
                    _LOGGER.warning(
                        "Ferroli MQTT credential refresh failed (%s); keeping the last valid token",
                        type(renewal_err).__name__,
                    )
                await asyncio.sleep(delay)
                delay = min(delay * 2, 60)

    async def _poll_thermostat(self, sdid: str) -> None:
        delay = 1
        while not self._stopped:
            try:
                await self.async_refresh_thermostat(sdid)
                delay = 60
            except asyncio.CancelledError:
                raise
            except Exception as err:
                self._set_thermostat_state(sdid, None)
                self._update_thermostat_schedule_state(sdid)
                _LOGGER.warning(
                    "Ferroli thermostat poll failed (%s)", type(err).__name__
                )
                delay = min(max(delay * 2, 2), 60)
            await asyncio.sleep(delay)

    async def async_refresh_thermostat(self, sdid: str) -> None:
        """Refresh thermostat points and schedule through the normal REST poll."""
        lock = self._thermostat_poll_locks.setdefault(sdid, asyncio.Lock())
        async with lock:
            result = await self._api.thermostat_points(
                str(self.entry.data["device"]["device_code"]), sdid
            )
            programs = parse_thermostat_program_points(result)
            self._record_thermostat_rest_programs(sdid, programs)
            update = parse_thermostat_points(
                result, manual_temp_flag=self._thermostat_manual_temp_flags[sdid]
            )
            self._set_thermostat_state(sdid, update)
            self._update_thermostat_schedule_state(sdid)

    def _record_thermostat_rest_programs(
        self, sdid: str, programs: dict[int, list[int]]
    ) -> None:
        if not programs:
            return
        cached = self._thermostat_rest_programs.setdefault(sdid, {})
        cached.update({day: list(slots) for day, slots in programs.items()})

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
        if points:
            temperature_keys = (
                "program_temperature_t1",
                "program_temperature_t2",
                "program_temperature_t3",
            )
            if any(key in points for key in temperature_keys):
                readback = self._thermostat_program_temperature_readback.setdefault(
                    sdid, [None, None, None]
                )
                for band, key in enumerate(temperature_keys):
                    value = points.get(key)
                    if (
                        isinstance(value, (int, float))
                        and not isinstance(value, bool)
                        and 0 <= value <= 35
                        and (band == 0 or value > 4)
                    ):
                        readback[band] = float(value)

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
                _LOGGER.warning(
                    "Ferroli boiler REST poll failed (%s)", type(err).__name__
                )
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
                    "Ferroli gateway metadata poll failed (%s)", type(err).__name__
                )
                delay = min(max(delay * 2, 300), 1800)
            await asyncio.sleep(delay)

    async def publish(self, payload: bytes) -> None:
        if self._client is None:
            raise RuntimeError("Ferroli MQTT is not connected")
        await self._client.publish(self._publish_topic, payload, qos=1)

    def _require_schedule_control(self, sdid: str) -> None:
        if not get_entry_option(self.entry, CONFIRM_WEEKLY_SCHEDULE):
            raise RuntimeError(
                "Enable schedule sending during setup or in integration options"
            )
        children = self.entry.data["device"].get("child_devices")
        if not isinstance(children, list) or not any(
            isinstance(child, dict) and child.get("sdid") == sdid for child in children
        ):
            raise ValueError("A known thermostat child device is required")

    def _schedule_control_lock(self, sdid: str) -> asyncio.Lock:
        return self._thermostat_program_locks.setdefault(sdid, asyncio.Lock())

    def _schedule_packet(self, sdid: str, programs: dict[int, list[int]]) -> bytes:
        timezone_offset_hours = max(0, min(255, 12 - int(time.timezone / 3600)))
        return thermostat_program_command(
            sdid,
            programs,
            msg_id=self.next_message_id(),
            timezone_offset_hours=timezone_offset_hours,
        )

    def _update_thermostat_schedule_state(self, sdid: str) -> None:
        schedules = dict(self.state.get("thermostat_schedules", {}))
        schedule = {}
        programs = self._thermostat_programs.get(sdid)
        readback = self._thermostat_program_readback.get(sdid)
        rest_programs = self._thermostat_rest_programs.get(sdid)
        if readback:
            days = dict(rest_programs or {})
            days.update(readback)
            schedule["days"] = {day: list(slots) for day, slots in days.items()}
            schedule["source"] = "device_readback"
        elif programs is not None:
            schedule["days"] = {day: list(slots) for day, slots in programs.items()}
            schedule["source"] = "last_sent_local_cache"
        elif rest_programs is not None:
            schedule["days"] = {
                day: list(slots) for day, slots in rest_programs.items()
            }
            schedule["source"] = "device_readback"
        elif readback is not None:
            schedule["days"] = {}
            schedule["source"] = "device_readback"
        sent_temperatures = self._thermostat_program_temperatures.get(sdid, [])
        readback_temperatures = self._thermostat_program_temperature_readback.get(
            sdid, []
        )
        temperatures = []
        temperature_sources = []
        for band in range(3):
            sent_value = (
                sent_temperatures[band] if band < len(sent_temperatures) else None
            )
            readback_value = (
                readback_temperatures[band]
                if band < len(readback_temperatures)
                else None
            )
            if isinstance(sent_value, (int, float)) and not isinstance(
                sent_value, bool
            ):
                temperatures.append(sent_value)
                temperature_sources.append("sent_unconfirmed")
            elif isinstance(readback_value, (int, float)) and not isinstance(
                readback_value, bool
            ):
                temperatures.append(readback_value)
                temperature_sources.append("device_readback")
            else:
                temperatures.append(None)
                temperature_sources.append(None)
        if any(value is not None for value in temperatures):
            schedule["temperatures"] = temperatures
            schedule["temperature_sources"] = temperature_sources
        schedules[sdid] = schedule
        self.state["thermostat_schedules"] = schedules
        self.on_update(dict(self.state))

    def _record_thermostat_program_response(self, payload: bytes) -> bool:
        waiter = self._thermostat_program_read_waiter
        if waiter is None:
            return False
        sdid, day, future = waiter
        try:
            slots = parse_thermostat_program_response(payload, day)
        except ValueError:
            return False
        if future.done():
            return False
        self._thermostat_program_readback.setdefault(sdid, {})[day] = slots
        self._update_thermostat_schedule_state(sdid)
        future.set_result(slots)
        _LOGGER.debug(
            "Ferroli thermostat schedule response received: day=%d timestamp=%s bytes=%d",
            day,
            datetime.now(timezone.utc).isoformat(timespec="seconds"),
            len(payload),
        )
        return True

    async def read_thermostat_weekly_program(
        self, sdid: str, *, day: int | None = None, timeout: float = 10
    ) -> dict[str, dict[int, list[int]] | dict[int, str]]:
        """Query one day or the full week sequentially, retaining only responses."""
        self._require_schedule_control(sdid)
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
            raise ValueError(
                "Thermostat schedule timeout must be from 1 to 120 seconds"
            )
        timeout = float(timeout)
        if not 1 <= timeout <= 120:
            raise ValueError(
                "Thermostat schedule timeout must be from 1 to 120 seconds"
            )
        if day is not None and (
            isinstance(day, bool) or not isinstance(day, int) or not 0 <= day <= 6
        ):
            raise ValueError("Thermostat program day must be an integer from 0 to 6")

        days = range(7) if day is None else (day,)
        programs: dict[int, list[int]] = {}
        errors: dict[int, str] = {}
        async with self._thermostat_program_read_lock:
            async with self._schedule_control_lock(sdid):
                if day is None:
                    self._thermostat_program_readback[sdid] = {}
                    self._update_thermostat_schedule_state(sdid)
                for current_day in days:
                    self._thermostat_program_readback.setdefault(sdid, {}).pop(
                        current_day, None
                    )
                    self._update_thermostat_schedule_state(sdid)
                    loop = asyncio.get_running_loop()
                    future = loop.create_future()
                    waiter = (sdid, current_day, future)
                    try:
                        deadline = loop.time() + timeout
                        await asyncio.wait_for(self._mqtt_ready.wait(), timeout=timeout)
                        timezone_offset_hours = max(
                            0, min(255, 12 - int(time.timezone / 3600))
                        )
                        packet = thermostat_program_query(
                            sdid,
                            current_day,
                            msg_id=self.next_message_id(),
                            timezone_offset_hours=timezone_offset_hours,
                        )
                        sent_at = datetime.now(timezone.utc).isoformat(
                            timespec="seconds"
                        )
                        self._thermostat_program_read_waiter = waiter
                        remaining = deadline - loop.time()
                        if remaining <= 0:
                            raise TimeoutError
                        await asyncio.wait_for(self.publish(packet), timeout=remaining)
                        _LOGGER.debug(
                            "Ferroli thermostat schedule query published: "
                            "day=%d timestamp=%s bytes=%d",
                            current_day,
                            sent_at,
                            len(packet),
                        )
                        remaining = deadline - loop.time()
                        if remaining <= 0:
                            raise TimeoutError
                        programs[current_day] = await asyncio.wait_for(
                            future, timeout=remaining
                        )
                    except asyncio.CancelledError:
                        raise
                    except (
                        TimeoutError,
                        aiomqtt.MqttError,
                        OSError,
                        RuntimeError,
                    ) as err:
                        errors[current_day] = (
                            "timeout"
                            if isinstance(err, TimeoutError)
                            else type(err).__name__
                        )
                        _LOGGER.warning(
                            "Ferroli thermostat schedule read failed: day=%d error=%s",
                            current_day,
                            errors[current_day],
                        )
                    finally:
                        if self._thermostat_program_read_waiter is waiter:
                            self._thermostat_program_read_waiter = None
        return {"program": programs, "errors": errors}

    async def send_thermostat_weekly_program(
        self, sdid: str, programs: dict[int, list[int]]
    ) -> dict[str, int | str]:
        """Publish all seven days; MQTT delivery is not device confirmation."""
        self._require_schedule_control(sdid)
        if not isinstance(programs, dict) or set(programs) != set(range(7)):
            raise ValueError("A schedule must contain all seven days")
        if any(not isinstance(slots, (list, tuple)) for slots in programs.values()):
            raise ValueError("Each thermostat day schedule must be a slot sequence")
        normalized = {day: list(slots) for day, slots in programs.items()}
        async with self._schedule_control_lock(sdid):
            await self.publish(self._schedule_packet(sdid, normalized))
            self._thermostat_programs[sdid] = normalized
            self._thermostat_program_slot_programs.pop(sdid, None)
            self._thermostat_program_readback.pop(sdid, None)
            self._update_thermostat_schedule_state(sdid)
        return {"status": "sent", "days_sent": 7, "slots_sent": 336}

    async def send_thermostat_program_slot(
        self,
        sdid: str,
        day: int,
        slot: int,
        value: int,
        end_slot: int | None = None,
    ) -> dict[str, int | str]:
        """Publish a slot range from the last-sent schedule; no readback."""
        self._require_schedule_control(sdid)
        if isinstance(day, bool) or not isinstance(day, int) or not 0 <= day <= 6:
            raise ValueError("Thermostat schedule day must be an integer from 0 to 6")
        if isinstance(slot, bool) or not isinstance(slot, int) or not 0 <= slot < 48:
            raise ValueError("Thermostat schedule slot must be an integer from 0 to 47")
        if end_slot is None:
            end_slot = slot
        if (
            isinstance(end_slot, bool)
            or not isinstance(end_slot, int)
            or not slot <= end_slot < 48
        ):
            raise ValueError(
                "Thermostat schedule end slot must be from the start slot to 47"
            )
        if (
            isinstance(value, bool)
            or not isinstance(value, int)
            or value not in (0, 1, 2)
        ):
            raise ValueError("Thermostat schedule value must be 0, 1, or 2")

        def valid_day_program(slots: object) -> bool:
            return (
                isinstance(slots, (list, tuple))
                and len(slots) == 48
                and all(
                    isinstance(slot_value, int)
                    and not isinstance(slot_value, bool)
                    and slot_value in (0, 1, 2)
                    for slot_value in slots
                )
            )

        def cached_day_program() -> list[int] | None:
            schedules = (
                self._thermostat_programs.get(sdid),
                self._thermostat_program_slot_programs.get(sdid),
                self._thermostat_program_readback.get(sdid),
                self._thermostat_rest_programs.get(sdid),
            )
            for schedule in schedules:
                slots = schedule.get(day) if schedule is not None else None
                if isinstance(slots, (list, tuple)) and valid_day_program(slots):
                    return list(slots)
            return None

        baseline = cached_day_program()
        if baseline is None:
            result = await self.read_thermostat_weekly_program(sdid, day=day)
            queried_program = result["program"].get(day)
            if isinstance(queried_program, (list, tuple)) and valid_day_program(
                queried_program
            ):
                baseline = list(queried_program)
        if baseline is None:
            raise RuntimeError(
                "No complete schedule is available for this day; read this day "
                "or send a complete schedule first"
            )

        async with self._schedule_control_lock(sdid):
            previous = self._thermostat_programs.get(sdid)
            updated_day = cached_day_program() or list(baseline)
            updated_day[slot : end_slot + 1] = [value] * (end_slot - slot + 1)
            await self.publish(self._schedule_packet(sdid, {day: updated_day}))
            if (
                previous is not None
                and set(previous) == set(range(7))
                and all(valid_day_program(slots) for slots in previous.values())
            ):
                updated = {
                    current_day: list(slots) for current_day, slots in previous.items()
                }
                updated[day] = updated_day
                self._thermostat_programs[sdid] = updated
                self._thermostat_program_slot_programs.pop(sdid, None)
                self._thermostat_program_readback.pop(sdid, None)
                self._update_thermostat_schedule_state(sdid)
            else:
                slot_programs = {
                    current_day: list(slots)
                    for current_day, slots in self._thermostat_program_slot_programs.get(
                        sdid, {}
                    ).items()
                }
                slot_programs[day] = updated_day
                self._thermostat_program_slot_programs[sdid] = slot_programs
        result = {"status": "sent", "day": day, "slot": slot}
        if end_slot != slot:
            result["end_slot"] = end_slot
        return result

    async def send_thermostat_program_temperature(
        self, sdid: str, band: int, temperature: float
    ) -> dict[str, int | float | str]:
        """Publish one T1/T2/T3 value without claiming device confirmation."""
        self._require_schedule_control(sdid)
        async with self._schedule_control_lock(sdid):
            if isinstance(band, bool) or not isinstance(band, int) or not 0 <= band < 3:
                raise ValueError(
                    "Thermostat schedule temperature band must be 0, 1, or 2"
                )
            sent_values = self._thermostat_program_temperatures.get(sdid, [])
            readback_values = self._thermostat_program_temperature_readback.get(
                sdid, []
            )
            temperatures = []
            for current_band in range(3):
                if current_band == band:
                    value = temperature
                else:
                    sent_value = (
                        sent_values[current_band]
                        if current_band < len(sent_values)
                        else None
                    )
                    readback_value = (
                        readback_values[current_band]
                        if current_band < len(readback_values)
                        else None
                    )
                    value = (
                        sent_value
                        if isinstance(sent_value, (int, float))
                        and not isinstance(sent_value, bool)
                        else readback_value
                    )
                    if not isinstance(value, (int, float)) or isinstance(value, bool):
                        raise RuntimeError(
                            "Device readback for all T1/T2/T3 values is required"
                        )
                temperatures.append(value)
            payload = thermostat_program_temperatures_command(
                sdid,
                temperatures,
                changed_band=band,
                msg_id=self.next_message_id(),
                timezone_offset_hours=max(0, min(255, 12 - int(time.timezone / 3600))),
            )
            await self.publish(payload)
            sent_values = [round(float(value), 1) for value in temperatures]
            self._thermostat_program_temperatures[sdid] = sent_values
            self._update_thermostat_schedule_state(sdid)
        return {
            "status": "sent",
            "band": band,
            "temperature": sent_values[band],
        }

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

    async def _watch_boiler_telemetry(self) -> None:
        """Invalidate stale boiler state and force the MQTT context to reconnect."""
        while not self._stopped:
            await asyncio.sleep(60)
            if self._client is None or self._last_boiler_packet is None:
                continue
            age = time.monotonic() - self._last_boiler_packet
            if age <= BOILER_TELEMETRY_TIMEOUT:
                continue
            for key in BOILER_STATE_KEYS:
                self.state.pop(key, None)
            self.on_update(dict(self.state))
            _LOGGER.warning(
                "Ferroli MQTT telemetry stale for %.0f seconds; reconnecting", age
            )
            client = self._client
            self._last_boiler_packet = None
            await client.__aexit__(None, None, None)

    async def control_boiler_setpoint(
        self, payload: bytes, *, state_key: str, expected_value: float
    ) -> None:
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
                raise RuntimeError(
                    "Ferroli setpoint write was not confirmed by telemetry"
                )
            finally:
                self._boiler_control_waiter = None

    async def control_thermostat(
        self,
        payload: bytes,
        *,
        expected_mode: int,
        sdid: str | None = None,
        expected_temperature: float | None = None,
        expected_temperature_key: str = "room_manual_target_temperature",
        before_payload: bytes | None = None,
        expected_override_active: bool | None = None,
    ) -> None:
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
            sdid, getattr(self, "_thermostat_manual_temp_flag", None)
        )
        if manual_temp_flag is None:
            raise RuntimeError("Thermostat firmware profile is unavailable")
        async with lock:
            if before_payload is not None:
                if expected_override_active is not True:
                    raise ValueError(
                        "Override activation requires an active-state readback"
                    )
                await self.publish(before_payload)
                override_confirmed = False
                for attempt in range(3):
                    if attempt:
                        await asyncio.sleep(1)
                    points = parse_thermostat_points(
                        await self._api.thermostat_points(
                            str(self.entry.data["device"]["device_code"]), sdid
                        ),
                        manual_temp_flag=manual_temp_flag,
                    )
                    if (
                        points.get("room_mode") == expected_mode
                        and points.get("room_override_active") is True
                    ):
                        override_confirmed = True
                        break
                if not override_confirmed:
                    raise RuntimeError(
                        "Thermostat override activation was published but readback "
                        "did not confirm it"
                    )
            await self.publish(payload)
            last_readback = {}
            for attempt in range(3):
                if attempt:
                    await asyncio.sleep(1)
                points = parse_thermostat_points(
                    await self._api.thermostat_points(
                        str(self.entry.data["device"]["device_code"]), sdid
                    ),
                    manual_temp_flag=manual_temp_flag,
                )
                last_readback = {
                    "room_mode": points.get("room_mode"),
                    expected_temperature_key: points.get(expected_temperature_key),
                    "room_override_active": points.get("room_override_active"),
                }
                confirmed = points.get("room_mode") == expected_mode
                if expected_temperature is not None:
                    confirmed = (
                        confirmed
                        and points.get(expected_temperature_key) == expected_temperature
                    )
                if expected_override_active is not None:
                    confirmed = (
                        confirmed
                        and points.get("room_override_active")
                        == expected_override_active
                    )
                if confirmed:
                    self._set_thermostat_state(sdid, points)
                    self._update_thermostat_schedule_state(sdid)
                    return
            raise RuntimeError(
                "Thermostat command was published but readback did not confirm it "
                f"(expected mode={expected_mode}, "
                f"{expected_temperature_key}={expected_temperature}, "
                f"override_active={expected_override_active}; "
                f"latest readback={last_readback})"
            )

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
            await asyncio.gather(
                *self._thermostat_tasks.values(), return_exceptions=True
            )
        if self._boiler_task:
            self._boiler_task.cancel()
            await asyncio.gather(self._boiler_task, return_exceptions=True)
        if self._gateway_task:
            self._gateway_task.cancel()
            await asyncio.gather(self._gateway_task, return_exceptions=True)
        if self._watchdog_task:
            self._watchdog_task.cancel()
            await asyncio.gather(self._watchdog_task, return_exceptions=True)
        self._client = None
