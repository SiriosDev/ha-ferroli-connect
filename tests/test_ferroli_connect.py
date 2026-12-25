"""Focused contract and safety tests; no cloud or MQTT is contacted."""

import ast
import asyncio
import importlib
import json
import math
import re
import sys
import types
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import AsyncMock
from urllib.parse import quote

ROOT = Path(__file__).parents[1] / "custom_components" / "ferroli_connect"
sys.path.insert(0, str(ROOT))
from codec import (
    thermostat_program_active_slot_at,
    thermostat_program_temperature_at,
)


def test_manifest_and_api_contract():
    manifest = json.loads((ROOT / "manifest.json").read_text())
    assert manifest["config_flow"] is True
    assert "aiomqtt>=2.5.0,<3" in manifest["requirements"]
    api = (ROOT / "api.py").read_text()
    flow = (ROOT / "config_flow.py").read_text()
    assert '"api/token"' in api and '"password": password' in api
    assert '"token": api.token' in flow and '"password": user_input' not in flow
    assert '"api/current_user"' in api and '"api/mqtt/token"' in api
    assert "boiler_info" in api and "boiler_points" in api
    assert "apps/topiot_ferroli_temperature_controller/boiler_info/" in api
    assert "apps/topiot_ferroli_temperature_controller/boiler_points/" in api
    assert "api/users/" in api and "/devices/" in api
    assert "asyncio.Lock()" in api
    assert "page += 1" in api
    assert "expired_token" in api
    assert "access_token" in api
    sensor = (ROOT / "sensor.py").read_text()
    assert "SIGNAL_STRENGTH_DECIBELS_MILLIWATT" in sensor
    assert '"outdoor_temperature"' not in sensor
    assert '"water_pressure"' in sensor
    sensor_tree = ast.parse(sensor)
    sensors = next(
        node.value
        for node in sensor_tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "SENSORS"
            for target in node.targets
        )
    )
    assert not any(
        isinstance(item, ast.Tuple)
        and isinstance(item.elts[0], ast.Constant)
        and item.elts[0].value == "winter_summer_mode"
        for item in sensors.elts
    )
    assert "UnitOfPressure.BAR" in sensor


def test_login_accepts_access_token_response():
    api_tree = ast.parse((ROOT / "api.py").read_text())
    api_class = next(
        node
        for node in api_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliApi"
    )
    method = next(
        node
        for node in api_class.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "login"
    )
    namespace = {}
    exec(
        compile(
            ast.Module(body=[method], type_ignores=[]), str(ROOT / "api.py"), "exec"
        ),
        namespace,
    )
    client = types.SimpleNamespace(
        token=None,
        request=AsyncMock(return_value={"access_token": "token-value"}),
        current_user=AsyncMock(return_value={"slug": "user"}),
    )

    result = asyncio.run(namespace["login"](client, "user", "password"))

    assert result == {"slug": "user"}
    assert client.token == "token-value"
    client.request.assert_awaited_once_with(
        "POST",
        "api/token",
        data={"username": "user", "password": "password"},
        auth=False,
    )
    client.current_user.assert_awaited_once_with()


def test_obsolete_winter_summer_sensor_is_removed_only_for_its_entry():
    sensor_tree = ast.parse((ROOT / "sensor.py").read_text())
    cleanup = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "_remove_obsolete_winter_summer_sensor"
    )
    registry = None
    namespace = {
        "DOMAIN": "ferroli_connect",
        "er": types.SimpleNamespace(async_get=lambda _hass: registry),
    }

    def remove_for(owner):
        nonlocal registry
        removed = []
        entity_id = "sensor.boiler_winter_summer_mode"
        registry = types.SimpleNamespace(
            async_get_entity_id=lambda *args: entity_id,
            entities={entity_id: types.SimpleNamespace(config_entry_id=owner)},
            async_remove=removed.append,
        )
        exec(
            compile(
                ast.Module(body=[cleanup], type_ignores=[]),
                str(ROOT / "sensor.py"),
                "exec",
            ),
            namespace,
        )
        namespace["_remove_obsolete_winter_summer_sensor"](
            types.SimpleNamespace(),
            types.SimpleNamespace(
                entry_id="entry",
                data={"device": {"slug": "boiler"}},
            ),
        )
        return removed

    assert remove_for("entry") == ["sensor.boiler_winter_summer_mode"]
    assert remove_for("another-entry") == []


def test_winter_summer_sensor_is_added_only_after_valid_mode():
    sensor_tree = ast.parse((ROOT / "sensor.py").read_text())
    functions = [
        node
        for node in sensor_tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name
        in {
            "_has_winter_summer_mode",
            "_setup_winter_summer_mode_sensor",
        }
    ]
    callbacks = {}
    unsubscribed = []
    added = []

    def connect(_hass, signal, callback):
        callbacks[signal] = callback

        def unsubscribe():
            callbacks.pop(signal, None)
            unsubscribed.append(signal)

        return unsubscribe

    namespace = {
        "DOMAIN": "ferroli_connect",
        "WINTER_SUMMER_MODE_STATES": {
            0: "summer",
            1: "winter",
            2: "off",
        },
        "FerroliWaterSensor": lambda *args: args,
        "async_dispatcher_connect": connect,
    }
    exec(
        compile(
            ast.Module(body=functions, type_ignores=[]), str(ROOT / "sensor.py"), "exec"
        ),
        namespace,
    )

    unload_callbacks = []
    entry = types.SimpleNamespace(
        entry_id="entry",
        data={"device": {"slug": "boiler"}},
        async_on_unload=unload_callbacks.append,
    )
    hass = types.SimpleNamespace(
        data={"ferroli_connect": {"entry": types.SimpleNamespace(state={})}}
    )

    def add_entities(entities):
        added.extend(entities)

    namespace["_setup_winter_summer_mode_sensor"](hass, entry, add_entities)
    assert not added
    signal = "ferroli_connect_entry_update"
    update = callbacks[signal]
    update({"winter_summer_mode": 3})
    assert not added
    update({"winter_summer_mode": 1})
    assert len(added) == 1
    assert added[0][2:] == (
        "winter_summer_mode",
        "winter_summer_mode",
        "winter_summer_mode",
    )
    assert unsubscribed == [signal]
    unload_callbacks[0]()
    assert unsubscribed == [signal]
    update({"winter_summer_mode": 2})
    assert len(added) == 1

    callbacks.clear()
    added.clear()
    hass.data["ferroli_connect"]["entry"].state = {"winter_summer_mode": 0}
    namespace["_setup_winter_summer_mode_sensor"](hass, entry, add_entities)
    assert len(added) == 1
    assert not callbacks


def test_aiomqtt_v2_tls_constructor_contract():
    manifest = json.loads((ROOT / "manifest.json").read_text())
    requirement = next(r for r in manifest["requirements"] if r.startswith("aiomqtt"))
    assert ">=2.5.0" in requirement and "<3" in requirement
    runtime = (ROOT / "runtime.py").read_text()
    assert "from homeassistant.util.ssl import client_context" in runtime
    assert '"tls_context": client_context()' in runtime
    assert "ssl.create_default_context" not in runtime
    assert "client_context_no_verify" not in runtime
    assert '"ssl_context":' not in runtime


def test_refresh_rejected_token_enters_auth_recovery():
    api = (ROOT / "api.py").read_text()
    refresh = api[api.index("    async def refresh"):].splitlines()
    refresh = "\n".join(refresh)
    assert "except aiohttp.ClientResponseError as err" in refresh
    assert "if err.status == 400" in refresh
    assert 'raise PermissionError("Ferroli token refresh was rejected")' in refresh
    api_tree = ast.parse(api)
    api_class = next(
        node
        for node in api_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliApi"
    )
    refresh_method = next(
        node
        for node in api_class.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "refresh"
    )
    response_handler = next(
        node
        for node in ast.walk(refresh_method)
        if isinstance(node, ast.ExceptHandler)
        and ast.unparse(node.type) == "aiohttp.ClientResponseError"
    )
    assert any(
        isinstance(node, ast.Raise) and node.exc is None
        for statement in response_handler.body
        for node in ast.walk(statement)
    )


def test_refresh_preserves_non_auth_errors_and_validates_token():
    api = (ROOT / "api.py").read_text()
    refresh = api[api.index("    async def refresh"):].splitlines()
    refresh = "\n".join(refresh)
    assert 'raise ValueError("Token refresh response has no token")' in refresh
    assert all(f'result.get("{key}")' in refresh for key in ("token", "access", "access_token"))


def test_boiler_telemetry_watchdog_invalidates_and_reconnects():
    runtime = (ROOT / "runtime.py").read_text()
    assert "BOILER_TELEMETRY_TIMEOUT = 15 * 60" in runtime
    assert "_watch_boiler_telemetry" in runtime
    assert "self.state.pop(key, None)" in runtime
    assert "Ferroli MQTT telemetry stale" in runtime
    assert "await client.__aexit__(None, None, None)" in runtime


def test_setup_failure_closes_runtime_and_delegates_reauth_to_home_assistant():
    # Isolate the setup handler without importing Home Assistant or contacting MQTT.
    setup = ast.parse((ROOT / "__init__.py").read_text())
    function = next(
        node
        for node in setup.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "async_setup_entry"
    )
    auth_failed = type("ConfigEntryAuthFailed", (Exception,), {})
    not_ready = type("ConfigEntryNotReady", (Exception,), {})

    async def check(error, expected_type):
        runtime = types.SimpleNamespace(
            start=AsyncMock(side_effect=error), close=AsyncMock()
        )
        namespace = {
            "HomeAssistant": object,
            "ConfigEntry": object,
            "FerroliRuntime": lambda *args: runtime,
            "ConfigEntryAuthFailed": auth_failed,
            "ConfigEntryNotReady": not_ready,
            "aiohttp": types.SimpleNamespace(
                ClientError=type("ClientError", (Exception,), {})
            ),
            "_LOGGER": types.SimpleNamespace(critical=lambda *args, **kwargs: None),
        }
        exec(
            compile(
                ast.Module(body=[function], type_ignores=[]),
                str(ROOT / "__init__.py"),
                "exec",
            ),
            namespace,
        )
        # No config_entries manager: authentication failure must only raise for HA to handle.
        try:
            await namespace["async_setup_entry"](object(), object())
        except expected_type as err:
            if isinstance(error, (PermissionError, OSError, TimeoutError)):
                assert err.__cause__ is error
            else:
                assert err is error
        else:
            raise AssertionError("setup failure was swallowed")
        runtime.close.assert_awaited_once_with()

    asyncio.run(check(PermissionError("expired"), auth_failed))
    asyncio.run(check(OSError("offline"), not_ready))
    asyncio.run(check(TimeoutError("timeout"), not_ready))
    asyncio.run(check(RuntimeError("setup failed"), RuntimeError))


def test_climate_exposes_gated_thermostat_modes_and_presets():
    climate = (ROOT / "climate.py").read_text()
    assert "_attr_available = False" in climate
    assert '_attr_translation_key = "room_thermostat"' in climate
    assert "_attr_native_temperature_unit = UnitOfTemperature.CELSIUS" in climate
    assert "_attr_native_current_temperature" in climate
    assert "_attr_current_temperature" not in climate
    assert '"effective_room_target_temperature"' in climate
    assert '"overridden_room_target_temperature"' in climate
    assert "_attr_native_target_temperature" in climate
    assert "_attr_target_temperature" not in climate
    assert "_attr_temperature_unit" not in climate
    assert "control_thermostat" in climate
    assert "relay_command" not in climate
    assert "DHW" not in climate
    assert "THERMOSTAT_MODE_PROGRAMMING" in climate
    assert "THERMOSTAT_MODE_VACATION" in climate
    assert '"heat": THERMOSTAT_MODE_MANUAL' in climate
    assert '"vacation": THERMOSTAT_MODE_VACATION' in climate
    assert '"programming": THERMOSTAT_MODE_PROGRAMMING' in climate
    assert '_attr_preset_modes = ["heat", "programming", "vacation"]' in climate
    icons = json.loads((ROOT / "icons.json").read_text())
    assert icons["entity"]["climate"]["room_thermostat"]["state_attributes"][
        "preset_mode"
    ] == {
        "default": "mdi:thermostat",
        "state": {
            "heat": "mdi:hand-extended",
            "vacation": "mdi:bag-checked",
            "programming": "mdi:calendar-clock",
        },
    }
    assert "Heat requires a saved manual target temperature" in climate
    assert "OFF requires a known active thermostat mode" not in climate
    assert "ClimateEntityFeature.TARGET_TEMPERATURE" in climate
    assert "ClimateEntityFeature.PRESET_MODE" in climate
    assert "thermostat_mode_command" in climate
    assert "NotImplementedError" not in climate
    assert "thermostat_temperature_command" in climate
    assert "thermostat_override_temperature_command" in climate
    assert "thermostat_override_state_command" in climate
    assert '"room_override_target_temperature"' in climate
    assert '"room_override_active"' in climate


def test_climate_target_attributes_follow_effective_and_override_telemetry():
    climate_tree = ast.parse((ROOT / "climate.py").read_text())
    climate_class = next(
        node
        for node in climate_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliHeating"
    )
    update = next(
        node
        for node in climate_class.body
        if isinstance(node, ast.FunctionDef) and node.name == "_handle_update"
    )
    namespace = {
        "callback": lambda function: function,
        "THERMOSTAT_MODE_MANUAL": 1,
        "THERMOSTAT_MODE_OFF": 4,
        "THERMOSTAT_MODE_PROGRAMMING": 0,
        "ACTIVE_MODES": (0, 1, 2),
        "MODE_TO_PRESET": {},
        "HVACMode": types.SimpleNamespace(OFF="off", HEAT="heat"),
    }
    exec(
        compile(
            ast.Module(body=[update], type_ignores=[]), str(ROOT / "climate.py"), "exec"
        ),
        namespace,
    )

    class Entity:
        def async_write_ha_state(self):
            pass

    entity = Entity()
    update_state = namespace["_handle_update"]
    update_state(
        entity,
        {
            "room_mode": 0,
            "room_temperature": 20.5,
            "room_base_target_temperature": 19.0,
            "room_override_target_temperature": 22.0,
            "room_override_active": False,
        },
    )
    assert entity._attr_extra_state_attributes == {
        "effective_room_target_temperature": 19.0,
        "overridden_room_target_temperature": 22.0,
    }
    update_state(
        entity,
        {
            "room_mode": 0,
            "room_temperature": 20.5,
            "room_base_target_temperature": 19.0,
            "room_override_target_temperature": 22.0,
            "room_override_active": True,
        },
    )
    assert (
        entity._attr_extra_state_attributes["effective_room_target_temperature"] == 22.0
    )
    update_state(
        entity,
        {
            "room_mode": 1,
            "room_manual_target_temperature": 21.5,
            "room_override_target_temperature": 22.0,
        },
    )
    assert (
        entity._attr_extra_state_attributes["effective_room_target_temperature"] == 21.5
    )


def test_programming_temperature_setter_activates_override_before_writing():
    climate_tree = ast.parse((ROOT / "climate.py").read_text())
    climate_class = next(
        node
        for node in climate_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliHeating"
    )
    setter = next(
        node
        for node in climate_class.body
        if isinstance(node, ast.AsyncFunctionDef)
        and node.name == "async_set_temperature"
    )
    namespace = {
        "THERMOSTAT_MODE_PROGRAMMING": 0,
        "THERMOSTAT_MODE_MANUAL": 1,
        "THERMOSTAT_MODE_OFF": 4,
        "thermostat_override_state_command": lambda sdid, active, **header: (
            "override_state",
            active,
        ),
        "thermostat_override_temperature_command": lambda sdid, temperature, **header: (
            "override_temperature",
            temperature,
        ),
        "thermostat_temperature_command": lambda sdid, temperature, **header: (
            "manual_temperature",
            temperature,
        ),
    }
    exec(
        compile(
            ast.Module(body=[setter], type_ignores=[]), str(ROOT / "climate.py"), "exec"
        ),
        namespace,
    )

    class Entity:
        sdid = "1234abcd"
        manual_temp_flag = 0x1010
        _state = {"room_mode": 0, "room_override_active": False}

        def __init__(self):
            self.runtime = types.SimpleNamespace(control_thermostat=AsyncMock())

        async def _control_allowed(self):
            return None

        def _header(self):
            return {"msg_id": 1}

    entity = Entity()
    asyncio.run(namespace["async_set_temperature"](entity, temperature=21.5))
    entity.runtime.control_thermostat.assert_awaited_once_with(
        ("override_temperature", 21.5),
        sdid="1234abcd",
        before_payload=("override_state", True),
        optimistic_state={
            "room_override_active": True,
            "room_override_target_temperature": 21.5,
        },
    )

    entity._state["room_override_active"] = True
    entity.runtime.control_thermostat.reset_mock()
    asyncio.run(namespace["async_set_temperature"](entity, temperature=22))
    entity.runtime.control_thermostat.assert_awaited_once_with(
        ("override_temperature", 22),
        sdid="1234abcd",
        before_payload=None,
        optimistic_state={
            "room_override_active": True,
            "room_override_target_temperature": 22.0,
        },
    )

    entity._state = {
        "room_mode": 1,
        "room_manual_target_temperature": 20.0,
    }
    entity.runtime.control_thermostat.reset_mock()
    asyncio.run(namespace["async_set_temperature"](entity, temperature=19.5))
    entity.runtime.control_thermostat.assert_awaited_once_with(
        ("manual_temperature", 19.5),
        sdid="1234abcd",
        before_payload=None,
        optimistic_state={"room_manual_target_temperature": 19.5},
    )


def test_thermostat_control_publishes_without_waiting_for_readback():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    methods = [
        node
        for node in runtime_class.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name
        in {
            "control_thermostat",
            "_request_thermostat_refresh",
            "_delayed_thermostat_refresh",
        }
    ]
    events = []
    delay_started = asyncio.Event()
    finish_delay = asyncio.Event()
    delays = []

    async def publish(payload):
        events.append(("publish", payload))

    async def sleep(delay):
        delays.append(delay)
        delay_started.set()
        await finish_delay.wait()

    namespace = {
        "asyncio": types.SimpleNamespace(
            Event=asyncio.Event,
            Lock=asyncio.Lock,
            create_task=asyncio.create_task,
            sleep=sleep,
        ),
        "THERMOSTAT_CONTROL_REFRESH_DELAY": 10,
    }
    exec(
        compile(
            ast.Module(body=methods, type_ignores=[]),
            str(ROOT / "runtime.py"),
            "exec",
        ),
        namespace,
    )

    runtime = types.SimpleNamespace(
        state={"thermostats": {"1234abcd": {"room_mode": 0}}},
        on_update=lambda state: events.append(("update", state)),
        _thermostat_control_locks={},
        _thermostat_control_refresh_tasks={},
        _thermostat_control_revisions={},
        _thermostat_poll_events={},
        _stopped=False,
        publish=publish,
        _api=types.SimpleNamespace(thermostat_points=AsyncMock()),
    )
    for method in methods:
        setattr(runtime, method.name, types.MethodType(namespace[method.name], runtime))

    async def exercise():
        await runtime.control_thermostat(
            b"temperature",
            sdid="1234abcd",
            before_payload=b"enable",
            optimistic_state={
                "room_override_active": True,
                "room_override_target_temperature": 17.5,
            },
        )
        await asyncio.wait_for(delay_started.wait(), timeout=1)
        assert delays == [10]
        assert "1234abcd" not in runtime._thermostat_poll_events
        finish_delay.set()
        await asyncio.wait_for(
            runtime._thermostat_control_refresh_tasks["1234abcd"], timeout=1
        )
        assert runtime._thermostat_poll_events["1234abcd"].is_set()

    asyncio.run(exercise())
    assert events == [
        ("publish", b"enable"),
        ("publish", b"temperature"),
        (
            "update",
            {
                "thermostats": {
                    "1234abcd": {
                        "room_mode": 0,
                        "room_override_active": True,
                        "room_override_target_temperature": 17.5,
                    }
                }
            },
        ),
    ]
    assert runtime._thermostat_poll_events["1234abcd"].is_set()
    assert runtime._thermostat_control_refresh_tasks == {}
    runtime._api.thermostat_points.assert_not_awaited()


def test_thermostat_refresh_does_not_overwrite_state_with_older_response():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    refresh = next(
        node
        for node in runtime_class.body
        if isinstance(node, ast.AsyncFunctionDef)
        and node.name == "async_refresh_thermostat"
    )
    namespace = {"asyncio": asyncio}
    exec(
        compile(
            ast.Module(body=[refresh], type_ignores=[]),
            str(ROOT / "runtime.py"),
            "exec",
        ),
        namespace,
    )

    async def verify():
        request_started = asyncio.Event()
        release_request = asyncio.Event()

        async def thermostat_points(*args):
            request_started.set()
            await release_request.wait()
            return {"room_manual_target_temperature": 21.0}

        runtime = types.SimpleNamespace(
            _thermostat_poll_locks={"1234abcd": asyncio.Lock()},
            _thermostat_control_revisions={"1234abcd": 0},
            _api=types.SimpleNamespace(thermostat_points=thermostat_points),
            entry=types.SimpleNamespace(
                data={"device": {"device_code": "gateway"}}
            ),
            state={
                "thermostats": {
                    "1234abcd": {"room_manual_target_temperature": 17.5}
                }
            },
        )
        refresh_task = asyncio.create_task(
            namespace["async_refresh_thermostat"](runtime, "1234abcd")
        )
        await asyncio.wait_for(request_started.wait(), timeout=1)
        runtime._thermostat_control_revisions["1234abcd"] += 1
        release_request.set()
        await asyncio.wait_for(refresh_task, timeout=1)
        assert runtime.state["thermostats"]["1234abcd"][
            "room_manual_target_temperature"
        ] == 17.5

    asyncio.run(verify())


def test_thermostat_refresh_replaces_optimistic_state_with_readback():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    refresh = next(
        node
        for node in runtime_class.body
        if isinstance(node, ast.AsyncFunctionDef)
        and node.name == "async_refresh_thermostat"
    )
    namespace = {
        "asyncio": asyncio,
        "parse_thermostat_program_points": lambda points: {},
        "parse_thermostat_points": lambda points, manual_temp_flag: points,
    }
    exec(
        compile(
            ast.Module(body=[refresh], type_ignores=[]),
            str(ROOT / "runtime.py"),
            "exec",
        ),
        namespace,
    )

    async def verify():
        async def thermostat_points(*args):
            return {"room_manual_target_temperature": 21.0}

        runtime = types.SimpleNamespace(
            _thermostat_poll_locks={"1234abcd": asyncio.Lock()},
            _thermostat_control_revisions={"1234abcd": 1},
            _thermostat_manual_temp_flags={"1234abcd": 0x1010},
            _api=types.SimpleNamespace(thermostat_points=thermostat_points),
            entry=types.SimpleNamespace(
                data={"device": {"device_code": "gateway"}}
            ),
            state={
                "thermostats": {
                    "1234abcd": {"room_manual_target_temperature": 17.5}
                }
            },
            _record_thermostat_rest_programs=lambda sdid, programs: None,
        )

        def set_state(sdid, points):
            runtime.state["thermostats"][sdid] = points

        runtime._set_thermostat_state = set_state
        runtime._update_thermostat_schedule_state = lambda sdid: None
        await namespace["async_refresh_thermostat"](runtime, "1234abcd")
        assert runtime.state["thermostats"]["1234abcd"][
            "room_manual_target_temperature"
        ] == 21.0

    asyncio.run(verify())


def test_thermostat_poll_wakes_for_requested_refresh():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    poll = next(
        node
        for node in runtime_class.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "_poll_thermostat"
    )
    namespace = {"asyncio": asyncio}
    exec(
        compile(
            ast.Module(body=[poll], type_ignores=[]),
            str(ROOT / "runtime.py"),
            "exec",
        ),
        namespace,
    )
    refresh_event = asyncio.Event()
    refresh_calls = []

    async def refresh(sdid):
        refresh_calls.append(sdid)
        refresh_event.set()
        if len(refresh_calls) == 2:
            runtime._stopped = True

    runtime = types.SimpleNamespace(
        _stopped=False,
        _thermostat_poll_events={"1234abcd": refresh_event},
        async_refresh_thermostat=refresh,
    )
    asyncio.run(namespace["_poll_thermostat"](runtime, "1234abcd"))
    assert refresh_calls == ["1234abcd"] * 2


def test_thermostat_state_is_isolated_for_each_secondary_device():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    set_state = next(
        node
        for node in runtime_class.body
        if isinstance(node, ast.FunctionDef) and node.name == "_set_thermostat_state"
    )
    namespace = {}
    exec(
        compile(
            ast.Module(body=[set_state], type_ignores=[]),
            str(ROOT / "runtime.py"),
            "exec",
        ),
        namespace,
    )
    runtime = types.SimpleNamespace(state={})
    runtime._set_thermostat_state = types.MethodType(
        namespace["_set_thermostat_state"], runtime
    )

    runtime._set_thermostat_state("sdid-1", {"room_temperature": 19.5})
    runtime._set_thermostat_state("sdid-2", {"room_temperature": 21.0})
    assert runtime.state["thermostats"] == {
        "sdid-1": {"room_temperature": 19.5},
        "sdid-2": {"room_temperature": 21.0},
    }

    runtime._set_thermostat_state("sdid-1", None)
    assert runtime.state["thermostats"] == {
        "sdid-2": {"room_temperature": 21.0},
    }


def test_thermostat_program_temperature_readback_is_separate_from_sent_values():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    methods = [
        node
        for node in runtime_class.body
        if isinstance(node, ast.FunctionDef)
        and node.name in {"_set_thermostat_state", "_update_thermostat_schedule_state"}
    ]
    namespace = {}
    exec(
        compile(
            ast.Module(body=methods, type_ignores=[]), str(ROOT / "runtime.py"), "exec"
        ),
        namespace,
    )
    updates = []
    runtime = types.SimpleNamespace(
        state={},
        _thermostat_programs={},
        _thermostat_program_slot_programs={},
        _thermostat_program_readback={},
        _thermostat_rest_programs={},
        _thermostat_program_temperatures={},
        _thermostat_program_temperature_readback={},
        on_update=updates.append,
    )
    for method in methods:
        setattr(runtime, method.name, types.MethodType(namespace[method.name], runtime))

    runtime._set_thermostat_state(
        "child",
        {
            "program_temperature_t1": 5.0,
            "program_temperature_t2": 20.0,
            "program_temperature_t3": 22.0,
        },
    )
    runtime._update_thermostat_schedule_state("child")
    schedule = runtime.state["thermostat_schedules"]["child"]
    assert schedule["temperatures"] == [5.0, 20.0, 22.0]
    assert schedule["temperature_sources"] == [
        "device_readback",
        "device_readback",
        "device_readback",
    ]
    device_day = [index % 3 for index in range(48)]
    sent_day = [2] * 48
    runtime._thermostat_programs["child"] = {0: [1] * 48, 1: sent_day}
    runtime._thermostat_rest_programs["child"] = {0: device_day}
    runtime._update_thermostat_schedule_state("child")
    schedule = runtime.state["thermostat_schedules"]["child"]
    assert schedule["days"] == {0: device_day, 1: sent_day}
    assert schedule["source"] == "device_readback"

    runtime._thermostat_program_temperatures["child"] = [5.5, None, 22.5]
    runtime._update_thermostat_schedule_state("child")
    schedule = runtime.state["thermostat_schedules"]["child"]
    assert schedule["temperatures"] == [5.0, 20.0, 22.0]
    assert schedule["temperature_sources"] == [
        "device_readback",
        "device_readback",
        "device_readback",
    ]
    assert updates[-1]["thermostat_schedules"]["child"] == schedule

    runtime._thermostat_program_temperatures["child"] = [None, None, None]
    runtime._set_thermostat_state(
        "child",
        {
            "program_temperature_t1": 4.0,
            "program_temperature_t2": 4.1,
            "program_temperature_t3": 22.0,
        },
    )
    runtime._update_thermostat_schedule_state("child")
    schedule = runtime.state["thermostat_schedules"]["child"]
    assert schedule["temperatures"] == [4.0, 4.1, 22.0]
    assert schedule["temperature_sources"] == [
        "device_readback",
        "device_readback",
        "device_readback",
    ]


def test_water_sensor_platform_is_distinct_and_read_only():
    assert '"sensor"' in (ROOT / "const.py").read_text()
    sensor = (ROOT / "sensor.py").read_text()
    assert "_attr_translation_key = translation_key" in sensor
    assert '"heating_water_temperature"' in sensor
    assert '"domestic_hot_water_temperature"' in sensor
    assert "Heating water target" not in sensor  # targets moved to number.py (v0.1.6+)
    assert "Domestic hot water target" not in sensor
    assert ".publish(" not in sensor
    number = (ROOT / "number.py").read_text()
    assert "_attr_translation_key = translation_key" in number
    assert '"heating_water_target"' in number
    assert '"domestic_hot_water_target"' in number
    climate = (ROOT / "climate.py").read_text()
    assert '_attr_translation_key = "room_thermostat"' in climate
    assert "if not get_entry_option(self.entry, CONFIRM_CONTROL)" in climate


def test_entity_categories_distinguish_controls_from_diagnostics():
    number = (ROOT / "number.py").read_text()
    sensor = (ROOT / "sensor.py").read_text()
    climate = (ROOT / "climate.py").read_text()
    binary_sensor = (ROOT / "binary_sensor.py").read_text()
    assert "_attr_entity_category = EntityCategory.CONFIG" in number
    assert "_attr_entity_category = EntityCategory.DIAGNOSTIC" in sensor
    assert "_attr_entity_category = None" in climate
    assert "_attr_has_entity_name = True" in climate
    assert "_attr_name = None" in climate
    assert 'if state_key == "room_temperature":' in sensor
    assert "self._attr_entity_category = None" in sensor
    assert "_attr_entity_category = EntityCategory.DIAGNOSTIC" in binary_sensor


def test_rest_program_poll_cache_keeps_known_days_when_response_is_partial():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    recorder = next(
        node
        for node in runtime_class.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "_record_thermostat_rest_programs"
    )
    namespace = {}
    exec(
        compile(
            ast.Module(body=[recorder], type_ignores=[]),
            str(ROOT / "runtime.py"),
            "exec",
        ),
        namespace,
    )
    runtime = types.SimpleNamespace(_thermostat_rest_programs={"child": {0: [0] * 48}})
    runtime._record_thermostat_rest_programs = types.MethodType(
        namespace["_record_thermostat_rest_programs"], runtime
    )

    monday = [1] * 48
    runtime._record_thermostat_rest_programs("child", {1: monday})
    runtime._record_thermostat_rest_programs("child", {})

    assert runtime._thermostat_rest_programs["child"] == {
        0: [0] * 48,
        1: [1] * 48,
    }
    assert runtime._thermostat_rest_programs["child"][1] is not monday


def test_boiler_setpoint_writes_update_optimistically_then_use_telemetry():
    const = (ROOT / "const.py").read_text()
    number = (ROOT / "number.py").read_text()
    assert '"number"' in const
    assert "get_entry_option(entry, CONFIRM_BOILER_SETPOINTS)" in number
    assert number.count("FerroliWaterTargetNumber") >= 2
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    methods = [
        node
        for node in runtime_class.body
        if isinstance(node, ast.AsyncFunctionDef)
        and node.name in {"_record_boiler_packet", "control_boiler_setpoint"}
    ]
    namespace = {
        "asyncio": asyncio,
        "decode_boiler_telemetry": lambda payload: {"target_temperature": 21.0},
    }
    exec(
        compile(
            ast.Module(body=methods, type_ignores=[]),
            str(ROOT / "runtime.py"),
            "exec",
        ),
        namespace,
    )
    updates = []
    published = []

    async def publish(payload):
        published.append(payload)

    runtime = types.SimpleNamespace(
        _boiler_control_lock=asyncio.Lock(),
        publish=publish,
        state={"target_temperature": 18.0},
        on_update=updates.append,
    )
    for method in methods:
        setattr(runtime, method.name, types.MethodType(namespace[method.name], runtime))
    asyncio.run(
        runtime.control_boiler_setpoint(
            b"boiler-target",
            state_key="target_temperature",
            expected_value=22.0,
        )
    )
    assert published == [b"boiler-target"]
    assert runtime.state["target_temperature"] == 22.0
    assert updates[-1]["target_temperature"] == 22.0
    asyncio.run(runtime._record_boiler_packet(b"telemetry"))
    assert runtime.state["target_temperature"] == 21.0


def test_weekly_program_runtime_reports_sent_and_updates_shadow_after_publish():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    method_names = {
        "_require_schedule_control",
        "_schedule_control_lock",
        "_schedule_packet",
        "_request_thermostat_refresh",
        "_delayed_thermostat_refresh",
        "_update_thermostat_schedule_state",
        "send_thermostat_weekly_program",
        "send_thermostat_program_slot",
    }
    methods = [
        node
        for node in runtime_class.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name in method_names
    ]
    calls = []

    def build_packet(sdid, programs, **header):
        calls.append((sdid, programs, header))
        return b"schedule-packet"

    namespace = {
        "asyncio": asyncio,
        "time": importlib.import_module("time"),
        "CONFIRM_WEEKLY_SCHEDULE": "confirm_weekly_schedule",
        "get_entry_option": lambda entry, key: entry.options.get(
            key, entry.data.get(key, False)
        ),
        "thermostat_program_command": build_packet,
        "THERMOSTAT_CONTROL_REFRESH_DELAY": 10,
    }
    exec(
        compile(
            ast.Module(body=methods, type_ignores=[]), str(ROOT / "runtime.py"), "exec"
        ),
        namespace,
    )
    entry = types.SimpleNamespace(
        entry_id="entry",
        data={"device": {"child_devices": [{"sdid": "child"}]}},
        options={"confirm_weekly_schedule": True},
    )
    runtime = types.SimpleNamespace(
        entry=entry,
        _thermostat_program_locks={},
        _thermostat_programs={},
        _thermostat_program_slot_programs={},
        _thermostat_program_readback={},
        _thermostat_rest_programs={},
        _thermostat_program_temperatures={},
        _thermostat_program_temperature_readback={},
        _thermostat_control_revisions={},
        _thermostat_control_refresh_tasks={},
        _thermostat_poll_events={},
        _stopped=False,
        state={},
        on_update=lambda state: None,
        publish=AsyncMock(),
        next_message_id=lambda: 9,
    )
    for method_name in method_names:
        setattr(runtime, method_name, types.MethodType(namespace[method_name], runtime))

    programs = {day: [day % 3] * 48 for day in range(7)}
    runtime.read_thermostat_weekly_program = AsyncMock(
        return_value={"program": {}, "errors": {2: "timeout"}}
    )
    try:
        asyncio.run(runtime.send_thermostat_program_slot("child", 2, 17, 1))
    except RuntimeError as err:
        assert "No complete schedule is available for this day" in str(err)
    else:
        raise AssertionError("single-slot send accepted without a day baseline")
    runtime.publish.assert_not_awaited()
    runtime.read_thermostat_weekly_program.assert_awaited_once_with("child", day=2)

    runtime.read_thermostat_weekly_program.reset_mock()
    runtime.read_thermostat_weekly_program.return_value = {
        "program": {2: programs[2]},
        "errors": {},
    }
    response = asyncio.run(runtime.send_thermostat_program_slot("child", 2, 17, 1))
    assert response == {"status": "sent", "day": 2, "slot": 17}
    runtime.publish.assert_awaited_once_with(b"schedule-packet")
    assert calls[0][1] == {2: [2] * 17 + [1] + [2] * 30}
    assert runtime._thermostat_programs == {}
    assert runtime._thermostat_program_slot_programs["child"][2] == calls[0][1][2]

    runtime.publish.reset_mock()
    runtime.read_thermostat_weekly_program.reset_mock()
    runtime._thermostat_program_slot_programs.clear()
    runtime._thermostat_rest_programs["child"] = {2: programs[2]}
    response = asyncio.run(runtime.send_thermostat_program_slot("child", 2, 18, 0))
    assert response == {"status": "sent", "day": 2, "slot": 18}
    runtime.publish.assert_awaited_once_with(b"schedule-packet")
    runtime.read_thermostat_weekly_program.assert_not_awaited()
    assert calls[1][1] == {2: [2] * 18 + [0] + [2] * 29}

    runtime.publish.reset_mock()
    entry.options["confirm_weekly_schedule"] = False
    try:
        asyncio.run(runtime.send_thermostat_weekly_program("child", programs))
    except RuntimeError as err:
        assert "Enable schedule sending" in str(err)
    else:
        raise AssertionError("weekly send accepted while opt-in was disabled")
    runtime.publish.assert_not_awaited()
    entry.options["confirm_weekly_schedule"] = True

    response = asyncio.run(runtime.send_thermostat_weekly_program("child", programs))
    assert response == {"status": "sent", "days_sent": 7, "slots_sent": 336}
    runtime.publish.assert_awaited_once_with(b"schedule-packet")
    assert runtime._thermostat_programs["child"] == programs
    assert runtime._thermostat_program_slot_programs == {}
    assert runtime.state["thermostat_schedules"]["child"]["days"] == programs
    assert calls[2][1] == programs

    runtime.publish.reset_mock()
    response = asyncio.run(runtime.send_thermostat_program_slot("child", 2, 17, 1))
    assert response == {"status": "sent", "day": 2, "slot": 17}
    runtime.publish.assert_awaited_once_with(b"schedule-packet")
    assert calls[3][1] == {2: runtime._thermostat_programs["child"][2]}
    assert runtime._thermostat_programs["child"][2][17] == 1

    runtime.publish.reset_mock()
    response = asyncio.run(
        runtime.send_thermostat_program_slot("child", 2, 12, 1, end_slot=14)
    )
    assert response == {"status": "sent", "day": 2, "slot": 12, "end_slot": 14}
    runtime.publish.assert_awaited_once_with(b"schedule-packet")
    assert calls[4][1][2][12:15] == [1, 1, 1]
    assert runtime._thermostat_programs["child"][2][11] == 2
    assert runtime._thermostat_programs["child"][2][15] == 2

    runtime.publish.reset_mock()
    try:
        asyncio.run(
            runtime.send_thermostat_program_slot("child", 2, 12, 1, end_slot=11)
        )
    except ValueError as err:
        assert "end slot" in str(err)
    else:
        raise AssertionError("range ending before its start was accepted")
    runtime.publish.assert_not_awaited()

    before_failed_publish = {
        day: list(slots) for day, slots in runtime._thermostat_programs["child"].items()
    }
    runtime.publish = AsyncMock(side_effect=RuntimeError("MQTT unavailable"))
    try:
        asyncio.run(runtime.send_thermostat_program_slot("child", 2, 17, 2))
    except RuntimeError as err:
        assert str(err) == "MQTT unavailable"
    else:
        raise AssertionError("failed MQTT publish was reported as sent")
    assert runtime._thermostat_programs["child"] == before_failed_publish

    runtime._thermostat_programs.clear()
    runtime._thermostat_program_slot_programs["child"] = {2: [2] * 48}
    before_failed_slot_publish = {
        day: list(slots)
        for day, slots in runtime._thermostat_program_slot_programs["child"].items()
    }
    try:
        asyncio.run(runtime.send_thermostat_program_slot("child", 2, 17, 1))
    except RuntimeError as err:
        assert str(err) == "MQTT unavailable"
    else:
        raise AssertionError("failed MQTT publish was reported as sent")
    assert runtime._thermostat_program_slot_programs["child"] == (
        before_failed_slot_publish
    )


def test_weekly_program_runtime_reads_responses_sequentially_and_keeps_partial_days():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    method_names = {
        "_require_schedule_control",
        "_schedule_control_lock",
        "_update_thermostat_schedule_state",
        "_record_thermostat_program_response",
        "read_thermostat_weekly_program",
    }
    methods = [
        node
        for node in runtime_class.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name in method_names
    ]
    slots_by_day = {day: [day % 3] * 48 for day in range(7)}

    def build_query(_sdid, day, **_header):
        return bytes((day,))

    def parse_response(payload, day):
        if len(payload) != 49 or payload[0] != day:
            raise ValueError("unmatched day")
        return list(payload[1:])

    namespace = {
        "asyncio": asyncio,
        "datetime": datetime,
        "timezone": timezone,
        "time": importlib.import_module("time"),
        "aiomqtt": types.SimpleNamespace(MqttError=type("MqttError", (Exception,), {})),
        "_LOGGER": importlib.import_module("logging").getLogger(__name__),
        "CONFIRM_WEEKLY_SCHEDULE": "confirm_weekly_schedule",
        "get_entry_option": lambda entry, key: entry.options.get(key, False),
        "thermostat_program_query": build_query,
        "parse_thermostat_program_response": parse_response,
    }
    exec(
        compile(
            ast.Module(body=methods, type_ignores=[]), str(ROOT / "runtime.py"), "exec"
        ),
        namespace,
    )
    entry = types.SimpleNamespace(
        data={"device": {"child_devices": [{"sdid": "child"}]}},
        options={"confirm_weekly_schedule": True},
    )
    runtime = types.SimpleNamespace(
        entry=entry,
        state={},
        _thermostat_program_locks={},
        _thermostat_program_readback={},
        _thermostat_rest_programs={},
        _thermostat_program_temperature_readback={},
        _thermostat_program_read_waiter=None,
        _thermostat_program_read_lock=asyncio.Lock(),
        _mqtt_ready=asyncio.Event(),
        _thermostat_program_temperatures={},
        _thermostat_programs={},
        _thermostat_program_slot_programs={},
        on_update=lambda _state: None,
        next_message_id=lambda: 1,
    )
    for method_name in method_names:
        setattr(runtime, method_name, types.MethodType(namespace[method_name], runtime))
    published_days = []

    async def publish_and_respond(packet):
        day = packet[0]
        published_days.append(day)
        runtime._record_thermostat_program_response(bytes((day, *slots_by_day[day])))

    runtime.publish = publish_and_respond
    runtime._mqtt_ready.set()

    async def exercise_reads():
        result = await runtime.read_thermostat_weekly_program("child", timeout=1)
        assert result == {"program": slots_by_day, "errors": {}}
        assert published_days == list(range(7))
        assert runtime.state["thermostat_schedules"]["child"]["source"] == (
            "device_readback"
        )
        assert runtime._thermostat_programs == {}

        runtime.publish = AsyncMock()
        result = await runtime.read_thermostat_weekly_program("child", day=3, timeout=1)
        assert result == {"program": {}, "errors": {3: "timeout"}}
        assert 3 not in runtime._thermostat_program_readback["child"]
        assert 3 not in runtime.state["thermostat_schedules"]["child"]["days"]
        runtime.publish.assert_awaited_once_with(b"\x03")

    asyncio.run(exercise_reads())


def test_program_temperature_number_write_cache_updates_only_after_publish():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    method_names = {
        "_require_schedule_control",
        "_schedule_control_lock",
        "_update_thermostat_schedule_state",
        "_request_thermostat_refresh",
        "_delayed_thermostat_refresh",
        "send_thermostat_program_temperature",
    }
    methods = [
        node
        for node in runtime_class.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name in method_names
    ]
    calls = []

    def build_temperatures(sdid, temperatures, *, changed_band, **header):
        calls.append((sdid, list(temperatures), changed_band, header))
        return b"temperature-packet"

    namespace = {
        "asyncio": asyncio,
        "time": importlib.import_module("time"),
        "CONFIRM_WEEKLY_SCHEDULE": "confirm_weekly_schedule",
        "get_entry_option": lambda entry, key: entry.options.get(
            key, entry.data.get(key, False)
        ),
        "thermostat_program_temperatures_command": build_temperatures,
        "THERMOSTAT_CONTROL_REFRESH_DELAY": 10,
    }
    exec(
        compile(
            ast.Module(body=methods, type_ignores=[]), str(ROOT / "runtime.py"), "exec"
        ),
        namespace,
    )
    entry = types.SimpleNamespace(
        data={"device": {"child_devices": [{"sdid": "child"}]}},
        options={"confirm_weekly_schedule": True},
    )
    updates = []
    runtime = types.SimpleNamespace(
        entry=entry,
        _thermostat_program_locks={},
        _thermostat_programs={},
        _thermostat_program_slot_programs={},
        _thermostat_program_readback={},
        _thermostat_rest_programs={},
        _thermostat_program_temperatures={},
        _thermostat_program_temperature_readback={"child": [19.0, 21.0, 23.5]},
        _thermostat_control_revisions={},
        _thermostat_control_refresh_tasks={},
        _thermostat_poll_events={},
        _stopped=False,
        state={},
        on_update=updates.append,
        publish=AsyncMock(),
        next_message_id=lambda: 7,
    )
    for method_name in method_names:
        setattr(runtime, method_name, types.MethodType(namespace[method_name], runtime))

    response = asyncio.run(
        runtime.send_thermostat_program_temperature("child", 0, 20.5)
    )
    assert response == {"status": "sent", "band": 0, "temperature": 20.5}
    runtime.publish.assert_awaited_once_with(b"temperature-packet")
    assert calls[0][0:3] == ("child", [20.5, 21.0, 23.5], 0)
    assert runtime.state["thermostat_schedules"]["child"]["temperatures"] == [
        20.5,
        21.0,
        23.5,
    ]
    assert runtime.state["thermostat_schedules"]["child"]["temperature_sources"] == [
        "sent_unconfirmed",
        "sent_unconfirmed",
        "sent_unconfirmed",
    ]
    assert updates[-1]["thermostat_schedules"]["child"]["temperatures"] == [
        20.5,
        21.0,
        23.5,
    ]

    runtime.publish = AsyncMock(side_effect=RuntimeError("MQTT unavailable"))
    try:
        asyncio.run(runtime.send_thermostat_program_temperature("child", 1, 21.0))
    except RuntimeError as err:
        assert str(err) == "MQTT unavailable"
    else:
        raise AssertionError("failed temperature publication was reported as sent")
    assert runtime._thermostat_program_temperatures["child"] == [20.5, 21.0, 23.5]

    runtime._thermostat_program_temperatures["child"] = [20.5, None, None]
    runtime._thermostat_program_temperature_readback["child"] = [19.0, None, None]
    runtime.publish = AsyncMock()
    try:
        asyncio.run(runtime.send_thermostat_program_temperature("child", 0, 20.5))
    except RuntimeError as err:
        assert "all T1/T2/T3 values" in str(err)
    else:
        raise AssertionError("temperature write proceeded without a full baseline")
    runtime.publish.assert_not_awaited()


def test_program_temperature_entities_are_gated_and_source_aware():
    init = (ROOT / "__init__.py").read_text()
    number = (ROOT / "number.py").read_text()
    sensor = (ROOT / "sensor.py").read_text()
    compact_init = "".join(init.split())
    assert "orget_entry_option(entry,CONFIRM_WEEKLY_SCHEDULE)" in compact_init
    assert "if get_entry_option(entry, CONFIRM_WEEKLY_SCHEDULE)" in number
    assert "send_thermostat_program_temperature" in number
    assert "_attr_native_min_value = 5" in number
    assert "_attr_native_max_value = 35" in number
    assert "_attr_native_step = 0.5" in number
    assert "thermostat_program_temperature_at" in sensor
    assert '"last_sent_local_cache"' in sensor
    assert 'attributes["write_status"] = "sent"' in sensor


def test_program_temperature_numbers_are_settable_before_first_send():
    number_tree = ast.parse((ROOT / "number.py").read_text())
    number_class = next(
        node
        for node in number_tree.body
        if isinstance(node, ast.ClassDef)
        and node.name == "FerroliProgramTemperatureNumber"
    )
    update_method = next(
        node
        for node in number_class.body
        if isinstance(node, ast.FunctionDef) and node.name == "_handle_update"
    )
    namespace = {"callback": lambda function: function}
    exec(
        compile(
            ast.Module(body=[update_method], type_ignores=[]),
            str(ROOT / "number.py"),
            "exec",
        ),
        namespace,
    )
    entity = types.SimpleNamespace(
        child_sdid="child",
        band=0,
        thermostat_device_id="thermostat-device",
        async_write_ha_state=lambda: None,
    )
    namespace["_handle_update"](entity, {"thermostat_schedules": {}})
    assert entity._attr_available
    assert entity._attr_native_value is None
    assert entity._attr_extra_state_attributes == {
        "program_temperature_band": 1,
        "thermostat_device_id": "thermostat-device",
    }

    namespace["_handle_update"](
        entity,
        {
            "thermostat_schedules": {
                "child": {
                    "temperatures": [18.5, None, None],
                    "temperature_sources": ["sent_unconfirmed", None, None],
                }
            }
        },
    )
    assert entity._attr_available
    assert entity._attr_native_value == 18.5
    assert entity._attr_extra_state_attributes == {
        "program_temperature_band": 1,
        "thermostat_device_id": "thermostat-device",
        "write_status": "sent",
    }


def test_program_temperature_sensor_forecasts_from_last_sent_week():
    sensor_tree = ast.parse((ROOT / "sensor.py").read_text())
    days_assignment = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "PROGRAM_DAYS"
            for target in node.targets
        )
    )
    sensor_class = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.ClassDef)
        and node.name == "FerroliProgramTemperatureSensor"
    )
    local_now = datetime(2026, 12, 20, 0, 0, tzinfo=timezone.utc)

    namespace = {
        "SensorEntity": object,
        "SensorDeviceClass": types.SimpleNamespace(TEMPERATURE="temperature"),
        "SensorStateClass": types.SimpleNamespace(MEASUREMENT="measurement"),
        "UnitOfTemperature": types.SimpleNamespace(CELSIUS="°C"),
        "DOMAIN": "ferroli_connect",
        "PROGRAM_DAYS": None,
        "callback": lambda function: function,
        "async_dispatcher_connect": lambda *args: None,
        "async_track_time_change": lambda *args, **kwargs: None,
        "secondary_device_info": lambda *args: {
            "identifiers": {("ferroli_connect", "gateway_12345678")}
        },
        "dr": types.SimpleNamespace(
            async_get=lambda hass: types.SimpleNamespace(
                devices=[
                    types.SimpleNamespace(
                        id="device-id",
                        identifiers={("ferroli_connect", "gateway_12345678")},
                    )
                ]
            )
        ),
        "dt_util": types.SimpleNamespace(now=lambda: local_now),
        "thermostat_program_active_slot_at": thermostat_program_active_slot_at,
        "thermostat_program_temperature_at": thermostat_program_temperature_at,
    }
    exec(
        compile(
            ast.Module(body=[days_assignment, sensor_class], type_ignores=[]),
            str(ROOT / "sensor.py"),
            "exec",
        ),
        namespace,
    )
    refresh_thermostat = AsyncMock()
    runtime = types.SimpleNamespace(
        state={}, async_refresh_thermostat=refresh_thermostat
    )
    hass = types.SimpleNamespace(data={"ferroli_connect": {"entry": runtime}})
    entry = types.SimpleNamespace(
        entry_id="entry",
        data={"device": {"slug": "gateway"}},
    )
    entity = namespace["FerroliProgramTemperatureSensor"](
        hass, entry, {"sdid": "12345678"}
    )
    asyncio.run(entity.async_update())
    refresh_thermostat.assert_awaited_once_with("12345678")
    entity.async_write_ha_state = lambda: None
    programs = {day: [day % 3] * 48 for day in range(7)}
    entity._handle_update(
        {
            "thermostat_schedules": {
                "12345678": {
                    "days": programs,
                    "source": "last_sent_local_cache",
                    "temperatures": [17.0, 20.0, 22.0],
                    "temperature_sources": [
                        "sent_unconfirmed",
                        "sent_unconfirmed",
                        "sent_unconfirmed",
                    ],
                }
            }
        }
    )
    assert entity._attr_available
    assert entity._attr_native_value == 17.0
    assert entity._attr_extra_state_attributes["active_day"] == "sunday"
    assert entity._attr_extra_state_attributes["active_time_range"] == "00:00-00:30"
    assert entity._attr_extra_state_attributes["active_band"] == "T1"
    assert len(entity._attr_extra_state_attributes["sunday"]) == 48
    assert entity._attr_extra_state_attributes["sunday"] == [1] * 48
    assert entity._attr_extra_state_attributes["monday"] == [2] * 48
    assert entity._attr_extra_state_attributes["tuesday"] == [3] * 48
    assert entity._attr_extra_state_attributes["slot_value_mapping"] == (
        "1 = T1, 2 = T2, 3 = T3"
    )
    assert "program_temperatures" not in entity._attr_extra_state_attributes
    assert "program_temperature_sources" not in entity._attr_extra_state_attributes
    assert "schedule_source" not in entity._attr_extra_state_attributes
    assert entity._attr_extra_state_attributes["write_status"] == "sent"
    assert entity._attr_extra_state_attributes["temperature_write_status"] == (
        "sent_unconfirmed"
    )
    assert entity._attr_extra_state_attributes["thermostat_device_id"] == "device-id"

    entity._handle_update(
        {
            "thermostat_schedules": {
                "12345678": {
                    "days": {0: programs[0]},
                    "source": "device_readback",
                }
            }
        }
    )
    assert "schedule_source" not in entity._attr_extra_state_attributes
    assert "write_status" not in entity._attr_extra_state_attributes
    assert entity._attr_extra_state_attributes["sunday"] == [1] * 48
    assert "monday" not in entity._attr_extra_state_attributes
    assert not entity._attr_available

    entity._handle_update(
        {
            "thermostat_schedules": {
                "12345678": {
                    "days": programs,
                    "source": "device_readback",
                    "temperatures": [17.0, 20.0, 22.0],
                    "temperature_sources": [
                        "device_readback",
                        "device_readback",
                        "device_readback",
                    ],
                }
            }
        }
    )
    assert "schedule_source" not in entity._attr_extra_state_attributes
    assert "write_status" not in entity._attr_extra_state_attributes
    assert "temperature_write_status" not in entity._attr_extra_state_attributes
    assert "program_temperatures" not in entity._attr_extra_state_attributes
    assert "program_temperature_sources" not in entity._attr_extra_state_attributes
    assert entity._attr_available
    assert entity._attr_native_value == 17.0

    entity._handle_update(
        {
            "thermostat_schedules": {
                "12345678": {
                    "days": programs,
                    "source": "device_readback",
                    "temperatures": [4.5, 4.1, 22.0],
                    "temperature_sources": [
                        "device_readback",
                        "device_readback",
                        "device_readback",
                    ],
                }
            }
        }
    )
    assert entity._attr_available
    assert entity._attr_native_value == 4.5
    assert all(
        len(entity._attr_extra_state_attributes[day]) == 48
        for day in (
            "sunday",
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
        )
    )

    entity._handle_update(
        {
            "thermostat_schedules": {
                "12345678": {"days": programs, "temperatures": [17.0, None, None]}
            }
        }
    )
    assert not entity._attr_available
    assert entity._attr_native_value is None
    assert entity._attr_extra_state_attributes["active_day"] == "sunday"
    assert entity._attr_extra_state_attributes["active_time_range"] == "00:00-00:30"
    assert entity._attr_extra_state_attributes["active_band"] == "T1"

    programs[0][1] = 2
    local_now = datetime(2026, 12, 20, 0, 30, tzinfo=timezone.utc)
    entity._handle_update(
        {
            "thermostat_schedules": {
                "12345678": {
                    "days": programs,
                    "source": "device_readback",
                    "temperatures": [17.0, 20.0, 22.0],
                }
            }
        }
    )
    assert entity._attr_available
    assert entity._attr_native_value == 22.0
    assert entity._attr_extra_state_attributes["active_day"] == "sunday"
    assert entity._attr_extra_state_attributes["active_time_range"] == "00:30-01:00"
    assert entity._attr_extra_state_attributes["active_band"] == "T3"


def test_weekly_program_services_require_opt_in_and_use_sent_status():
    const = (ROOT / "const.py").read_text()
    flow = (ROOT / "config_flow.py").read_text()
    service_source = (ROOT / "services.py").read_text()
    service_docs = (ROOT / "services.yaml").read_text()
    service_strings = json.loads((ROOT / "strings.json").read_text())["services"]
    weekly_fields = service_docs.split("set_schedule:\n", 1)[1].split(
        "\nset_schedule_slot:", 1
    )[0]
    default_day = re.search(
        r"(?m)^      default: (?:&default_weekday )?\[([0-9, ]+)\]$",
        weekly_fields,
    )
    assert default_day is not None
    assert [int(value) for value in default_day.group(1).split(",")] == [2] * 48
    assert all(
        re.search(
            rf"(?m)^    {day}:\n      required: true\n      default:",
            weekly_fields,
        )
        for day in (
            "sunday",
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
        )
    )
    assert "    program:" not in weekly_fields
    runtime = (ROOT / "runtime.py").read_text()
    assert "CONFIRM_WEEKLY_SCHEDULE" in const
    assert "default=False): bool" in flow
    compact_flow = "".join(flow.split())
    assert "get_entry_option(self.config_entry,CONFIRM_WEEKLY_SCHEDULE)" in compact_flow
    assert "SupportsResponse.ONLY" in service_source
    assert 'SERVICE_SET_SCHEDULE = "set_schedule"' in service_source
    assert 'SERVICE_SET_SCHEDULE_SLOT = "set_schedule_slot"' in service_source
    assert 'SERVICE_READ_SCHEDULE = "read_schedule"' in service_source
    assert "entry.entry_id != registered_device.config_entry_id" in service_source
    assert "registered_device.config_entries" not in service_source
    assert "_require_enabled(runtime)" in service_source
    assert "exactly 48 slots" in service_source
    assert "read_schedule" in service_source
    assert "timeout" in service_docs
    assert 'return {"status": "sent"' in runtime
    assert "readback" not in service_source.lower()
    schedule_description = service_strings["set_schedule"]["description"].lower()
    assert schedule_description
    assert not any(
        term in schedule_description
        for term in ("saved", "applied", "verified", "readback")
    )
    assert re.search(r"^\s+(name|description):", service_docs, re.MULTILINE) is None

    service_tree = ast.parse(service_source)
    normalizer = next(
        node
        for node in service_tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "_normalize_weekly_program_data"
    )

    class Invalid(ValueError):
        pass

    namespace = {
        "DAY_NAMES": (
            "sunday",
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
        ),
        "vol": types.SimpleNamespace(Invalid=Invalid),
    }
    exec(
        compile(
            ast.Module(body=[normalizer], type_ignores=[]),
            str(ROOT / "services.py"),
            "exec",
        ),
        namespace,
    )
    normalize = namespace["_normalize_weekly_program_data"]
    programs = {day: [2] * 48 for day in namespace["DAY_NAMES"]}
    assert normalize({"device_id": "thermostat", **programs}) == {
        "device_id": "thermostat",
        "program": programs,
    }
    assert normalize({"device_id": "thermostat", "program": programs}) == {
        "device_id": "thermostat",
        "program": programs,
    }
    for invalid_data in (
        {"device_id": "thermostat", "sunday": [2] * 48},
        {"device_id": "thermostat", "program": programs, **programs},
    ):
        try:
            normalize(invalid_data)
        except Invalid:
            pass
        else:
            raise AssertionError("incomplete or mixed weekly program was accepted")

    setup_tree = ast.parse((ROOT / "__init__.py").read_text())
    integration_setup = next(
        node
        for node in setup_tree.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "async_setup"
    )
    entry_setup = next(
        node
        for node in setup_tree.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "async_setup_entry"
    )
    assert any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "async_setup_services"
        for node in ast.walk(integration_setup)
    )
    assert not any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in {"async_setup_services", "async_register_services"}
        for node in ast.walk(entry_setup)
    )


def test_program_slot_selector_strings_are_validated_as_integer_bands():
    services_tree = ast.parse((ROOT / "services.py").read_text())
    validator_functions = [
        node
        for node in services_tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name
        in {
            "_slot_value",
            "_slot_selector_value",
            "_day_program",
            "_day_program_to_user_values",
        }
    ]

    class Invalid(ValueError):
        pass

    namespace = {"vol": types.SimpleNamespace(Invalid=Invalid)}
    exec(
        compile(
            ast.Module(body=validator_functions, type_ignores=[]),
            str(ROOT / "services.py"),
            "exec",
        ),
        namespace,
    )
    validate = namespace["_slot_selector_value"]
    assert [validate(value) for value in ("1", "2", "3", 1, 2, 3)] == [0, 1, 2, 0, 1, 2]
    for invalid_value in (True, "0", "4", "01", "invalid", 0, 4):
        try:
            validate(invalid_value)
        except Invalid:
            pass
        else:
            raise AssertionError(f"invalid program band accepted: {invalid_value!r}")
    assert namespace["_day_program"]([1, 2, 3] * 16) == [0, 1, 2] * 16
    assert namespace["_day_program_to_user_values"]([0, 1, 2]) == [1, 2, 3]

    range_validators = [
        node
        for node in services_tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name in {"_slot_index", "_slot_range"}
    ]
    exec(
        compile(
            ast.Module(body=range_validators, type_ignores=[]),
            str(ROOT / "services.py"),
            "exec",
        ),
        namespace,
    )
    normalize_range = namespace["_slot_range"]
    assert normalize_range({"start_time": 12, "end_time": 14}) == {
        "start_time": 12,
        "end_time": 14,
        "start_slot": 12,
        "end_slot": 14,
    }
    assert normalize_range({"slot": 47}) == {
        "slot": 47,
        "start_slot": 47,
        "end_slot": 47,
    }
    for invalid_range in (
        {"start_time": 14, "end_time": 13},
        {"start_time": 48},
        {"start_time": True},
        {"start_time": 12, "slot": 12},
        {"start_time": 12, "end_time": 13, "end_slot": 13},
    ):
        try:
            normalize_range(invalid_range)
        except Invalid:
            pass
        else:
            raise AssertionError(f"invalid time range accepted: {invalid_range!r}")

    service_docs = (ROOT / "services.yaml").read_text()
    assert 'value: "0"' in service_docs
    assert 'value: "1"' in service_docs
    assert 'value: "2"' in service_docs
    assert "start_time:" in service_docs
    assert "end_time:" in service_docs
    expected_times = [
        f"{hour:02d}:{minute:02d}" for hour in range(24) for minute in (0, 30)
    ]
    expected_options = [
        (time, str(index)) for time, index in zip(expected_times, range(48))
    ] * 2
    assert (
        re.findall(
            r'^\s+- label: "(\d{2}:\d{2})"\n\s+value: "(\d+)"$',
            service_docs,
            re.MULTILINE,
        )
        == expected_options
    )
    assert re.search(r"^\s+value: \d+$", service_docs, re.MULTILINE) is None
    assert "selector:\n        number:\n          min: 0" not in service_docs


def test_error_code_catalogue_reads_are_offloaded_from_event_loop():
    sensor_tree = ast.parse((ROOT / "sensor.py").read_text())
    sensor_setup = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "async_setup_entry"
    )
    repairs_tree = ast.parse((ROOT / "repairs.py").read_text())
    repair_flow = next(
        node
        for node in repairs_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "BoilerErrorRepairFlow"
    )
    repair_step = next(
        node
        for node in repair_flow.body
        if isinstance(node, ast.AsyncFunctionDef)
        and node.name == "async_step_select_model"
    )

    def has_executor_await(function):
        return any(
            isinstance(node, ast.Await)
            and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Attribute)
            and node.value.func.attr == "async_add_executor_job"
            and any(
                isinstance(argument, ast.Name)
                and argument.id == "_load_error_code_catalogue"
                for argument in node.value.args
            )
            for node in ast.walk(function)
        )

    assert has_executor_await(sensor_setup)
    assert has_executor_await(repair_step)


def test_config_flow_reauth_updates_entry_and_device_selection_is_unique():
    flow = (ROOT / "config_flow.py").read_text()
    compact_flow = "".join(flow.split())
    assert "entry_data: Mapping[str, Any]" in flow
    assert "async_step_reauth_confirm" in flow
    assert "self._get_reauth_entry()" in flow
    assert "async_update_reload_and_abort" in flow
    assert 'async_set_unique_id(str(device.get("slug")))' in flow
    assert "_abort_if_unique_id_configured()" in flow
    assert "CONFIRM_CONTROL: user_input[CONFIRM_CONTROL]" in flow
    assert "CONFIRM_BOILER_SETPOINTS:" in flow
    assert "CONFIRM_WEEKLY_SCHEDULE:" in flow
    assert (
        "default=get_entry_option(self.config_entry,CONFIRM_CONTROL)" in compact_flow
    )
    assert (
        "default=get_entry_option(self.config_entry,CONFIRM_BOILER_SETPOINTS)"
        in compact_flow
    )
    assert (
        "default=get_entry_option(self.config_entry,CONFIRM_WEEKLY_SCHEDULE)"
        in compact_flow
    )


def test_error_code_model_selector_defaults_to_none_and_uses_dropdown():
    flow = (ROOT / "config_flow.py").read_text()
    const = (ROOT / "const.py").read_text()
    assert "default=ERROR_CODE_MODEL_NONE" in flow
    assert flow.count("SelectSelectorMode.DROPDOWN") == 2
    assert "options=model_options" in flow
    assert "error_code_model_options" in flow
    assert 'DEFAULT_ERROR_CODE_MODEL = "bluehelix_hitech_rrt_c"' in const
    catalogues = ROOT / "error_codes"
    files = sorted(catalogues.rglob("*.json"))
    assert files
    package_name = "_ferroli_catalogue_test"
    package = types.ModuleType(package_name)
    package.__path__ = [str(ROOT)]
    sys.modules[package_name] = package
    for module_name in ("const", "error_catalogue"):
        qualified_name = f"{package_name}.{module_name}"
        spec = importlib.util.spec_from_file_location(
            qualified_name, ROOT / f"{module_name}.py"
        )
        module = importlib.util.module_from_spec(spec)
        sys.modules[qualified_name] = module
        spec.loader.exec_module(module)
    model_options = {
        option["value"]: option["label"]
        for option in sys.modules[
            f"{package_name}.error_catalogue"
        ].error_code_model_options()
    }
    assert model_options["none"] == "None / Third Party"
    assert len(model_options) == len(files) + 1
    for path in files:
        catalogue = json.loads(path.read_text(encoding="utf-8"))
        expected_name = " ".join(part.capitalize() for part in path.stem.split("_"))
        assert catalogue["name"] == expected_name
        assert model_options[path.stem] == f"{path.parent.name} - {expected_name}"


def test_initial_control_values_are_fallbacks_but_options_take_precedence():
    const = ast.parse((ROOT / "const.py").read_text())
    function = next(
        node
        for node in const.body
        if isinstance(node, ast.FunctionDef) and node.name == "get_entry_option"
    )
    namespace = {}
    exec(
        compile(
            ast.Module(body=[function], type_ignores=[]), str(ROOT / "const.py"), "exec"
        ),
        namespace,
    )
    get_entry_option = namespace["get_entry_option"]

    initial = types.SimpleNamespace(data={"confirm_control": True}, options={})
    overridden = types.SimpleNamespace(
        data={"confirm_control": True}, options={"confirm_control": False}
    )
    assert get_entry_option(initial, "confirm_control") is True
    assert get_entry_option(overridden, "confirm_control") is False


def test_climate_target_attribute_translations_exist_for_all_locales():
    for locale in ("en", "es", "it", "fr"):
        translation = json.loads((ROOT / "translations" / f"{locale}.json").read_text())
        attributes = translation["entity"]["climate"]["room_thermostat"][
            "state_attributes"
        ]
        assert attributes["effective_room_target_temperature"]["name"]
        assert attributes["overridden_room_target_temperature"]["name"]


def test_translation_keys_match_and_only_confirmed_writes_are_described():
    translations = [
        json.loads((ROOT / path).read_text())
        for path in (
            "strings.json",
            "translations/en.json",
            "translations/es.json",
            "translations/fr.json",
        )
    ]

    def keys(value):
        if isinstance(value, dict):
            return {key: keys(item) for key, item in value.items()}
        return None

    assert keys(translations[0]) == keys(translations[1]) == keys(translations[2])
    for translation in translations:
        assert (
            "relay" not in translation["options"]["step"]["init"]["description"].lower()
        )
        description = translation["options"]["step"]["init"]["description"].lower()
        assert "thermostat" in description or "termostato" in description
        assert any(
            term in description for term in ("heating", "calefacción", "chauffage")
        )
        assert any(
            term in description
            for term in (
                "domestic hot water",
                "agua caliente sanitaria",
                "eau chaude sanitaire",
            )
        )
        assert (
            "confirm_boiler_setpoints" in translation["options"]["step"]["init"]["data"]
        )
        assert set(translation["device"]) == {
            "gateway",
            "boiler",
            "thermostat",
            "thermostat_named",
            "heating",
            "domestic_hot_water",
        }
        assert translation["device"]["thermostat_named"]["name"].endswith("{name}")
        assert translation["device"]["gateway"]["name"]
        assert translation["device"]["boiler"]["name"]
        assert set(translation["entity"]) == {
            "climate",
            "binary_sensor",
            "sensor",
            "number",
        }
        assert set(translation["config"]["step"]["device"]["data"]) == {
            "device",
            "confirm_control",
            "confirm_boiler_setpoints",
            "confirm_weekly_schedule",
            "error_code_model",
        }
        assert translation["entity"]["climate"]["room_thermostat"]["name"]
        assert translation["entity"]["binary_sensor"]["heating_active"]["name"]
        assert translation["entity"]["binary_sensor"]["burner_active"]["name"]
        assert set(translation["entity"]["binary_sensor"]) == {
            "heating_active",
            "burner_active",
            "gateway_online",
            "gateway_is_active",
            "child_device_online",
        }
        assert translation["entity"]["sensor"]["heating_modulation"]["name"]
        program_attributes = translation["entity"]["sensor"]["program_temperature"][
            "state_attributes"
        ]
        assert "program_temperatures" not in program_attributes
        assert "program_temperature_sources" not in program_attributes
        assert program_attributes["active_band"]["name"]
        assert program_attributes["active_day"]["name"]
        assert program_attributes["active_time_range"]["name"]
        assert program_attributes["temperature_write_status"]["name"]
        services = translation["services"]
        assert set(services) == {"set_schedule", "set_schedule_slot", "read_schedule"}
        assert services["set_schedule_slot"]["fields"]["start_time"]["name"]
        assert services["set_schedule_slot"]["fields"]["end_time"]["name"]
        assert services["set_schedule_slot"]["fields"]["end_time"]["description"]
        for key in (
            "device_error_raw",
            "error_info_raw",
            "combined_error_code",
            "gateway_wifi_signal",
            "gateway_mcu_software",
            "gateway_wifi_software",
        ):
            assert translation["entity"]["sensor"][key]["name"]
        assert "raw_tlv_fields" not in translation["entity"]["sensor"]
    for translation in translations[:2]:
        assert (
            translation["entity"]["sensor"]["heating_water_temperature"]["name"]
            == "Water Temperature"
        )
        assert (
            translation["entity"]["sensor"]["domestic_hot_water_temperature"]["name"]
            == "Water Temperature"
        )
        assert (
            translation["entity"]["number"]["heating_water_target"]["name"]
            == "Water Target Temperature"
        )
        assert (
            translation["entity"]["number"]["domestic_hot_water_target"]["name"]
            == "Water Target Temperature"
        )
    spanish = translations[2]
    assert (
        spanish["entity"]["sensor"]["heating_water_temperature"]["name"]
        == "Temperatura Del Agua"
    )
    assert (
        spanish["entity"]["sensor"]["domestic_hot_water_temperature"]["name"]
        == "Temperatura Del Agua"
    )
    assert (
        spanish["entity"]["number"]["heating_water_target"]["name"]
        == "Objetivo De Temperatura Del Agua"
    )
    assert (
        spanish["entity"]["number"]["domestic_hot_water_target"]["name"]
        == "Objetivo De Temperatura Del Agua"
    )
    italian = json.loads((ROOT / "translations/it.json").read_text())
    assert italian["device"]["boiler"]["name"] == "Caldaia"
    assert (
        italian["entity"]["sensor"]["heating_modulation"]["name"]
        == "Modulazione Bruciatore"
    )
    italian_program_attributes = italian["entity"]["sensor"]["program_temperature"][
        "state_attributes"
    ]
    assert "program_temperatures" not in italian_program_attributes
    assert "program_temperature_sources" not in italian_program_attributes
    assert italian_program_attributes["active_band"]["name"] == "Temperatura Attiva"
    assert italian_program_attributes["active_day"]["name"] == "Giorno Attivo"
    assert italian_program_attributes["active_time_range"]["name"] == "Ora Attivo"
    assert italian_program_attributes["temperature_write_status"]["name"]
    assert (
        italian["entity"]["binary_sensor"]["burner_active"]["name"]
        == "Bruciatore Attivo"
    )
    assert italian["device"]["domestic_hot_water"]["name"] == "Acqua Calda Sanitaria"
    assert (
        italian["entity"]["sensor"]["heating_water_temperature"]["name"]
        == "Temperatura Acqua"
    )
    assert (
        italian["entity"]["sensor"]["domestic_hot_water_temperature"]["name"]
        == "Temperatura Acqua"
    )
    assert (
        italian["entity"]["number"]["heating_water_target"]["name"]
        == "Temperatura Target Acqua"
    )
    assert (
        italian["entity"]["number"]["domestic_hot_water_target"]["name"]
        == "Temperatura Target Acqua"
    )
    for key in (
        "device_error_raw",
        "error_info_raw",
        "combined_error_code",
        "gateway_wifi_signal",
        "gateway_mcu_software",
        "gateway_wifi_software",
    ):
        assert italian["entity"]["sensor"][key]["name"]
    assert "raw_tlv_fields" not in italian["entity"]["sensor"]


def test_error_code_name_and_new_locale_strings_are_translated():
    expected_names = {
        "en": "Error Code",
        "es": "Código De Error",
        "it": "Codice Errore",
        "fr": "Code D’Erreur",
        "el": "Κωδικός Σφάλματος",
        "pl": "Kod Błędu",
        "ro": "Cod De Eroare",
    }
    translations = {
        locale: json.loads(
            (ROOT / "translations" / f"{locale}.json").read_text(encoding="utf-8")
        )
        for locale in expected_names
    }
    for locale, translation in translations.items():
        assert (
            translation["entity"]["sensor"]["combined_error_code"]["name"]
            == expected_names[locale]
        )

    english = translations["en"]

    def untranslated_values(source, translated, path=""):
        if isinstance(source, dict):
            return [
                result
                for key, value in source.items()
                for result in untranslated_values(
                    value, translated[key], f"{path}.{key}"
                )
            ]
        if isinstance(source, list):
            return [
                result
                for index, value in enumerate(source)
                for result in untranslated_values(
                    value, translated[index], f"{path}[{index}]"
                )
            ]
        if (
            path.startswith(".selector.error_code_model.options.")
            and path.rsplit(".", maxsplit=1)[-1] != "none"
        ):
            return []
        if (
            isinstance(source, str)
            and source == translated
            and source != "Ferroli Connect"
        ):
            return [path]
        return []

    for locale in ("el", "pl"):
        assert untranslated_values(english, translations[locale]) == []


def test_weekly_services_and_selectors_are_translated_for_every_locale():
    for locale in ("en", "es", "it", "fr", "el", "pl", "ro"):
        translation = json.loads(
            (ROOT / "translations" / f"{locale}.json").read_text(encoding="utf-8")
        )
        assert set(translation["services"]) == {
            "set_schedule",
            "set_schedule_slot",
            "read_schedule",
        }
        assert set(translation["services"]["set_schedule_slot"]["fields"]) == {
            "device_id",
            "day",
            "start_time",
            "end_time",
            "value",
        }
        assert set(translation["selector"]["weekly_program_day"]["options"]) == {
            "sunday",
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
        }
        assert set(translation["selector"]["weekly_program_band"]["options"]) == {
            "1",
            "2",
            "3",
        }


def test_boiler_error_code_uses_raw_error_fields_and_info_bit():
    sensor_tree = ast.parse((ROOT / "sensor.py").read_text())
    function = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_boiler_error_code"
    )
    codec_tree = ast.parse((ROOT / "codec.py").read_text())
    error_parser = next(
        node
        for node in codec_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "parse_boiler_error"
    )
    namespace = {}
    exec(
        compile(
            ast.Module(body=[error_parser, function], type_ignores=[]),
            str(ROOT / "sensor.py"),
            "exec",
        ),
        namespace,
    )
    get_code = namespace["_boiler_error_code"]
    assert get_code({"error_info_raw": "0x02", "device_error_raw": "0x01"}) == "A01"
    assert get_code({"error_info_raw": "0x00", "device_error_raw": "0x01"}) == "F01"
    assert get_code({"error_info_raw": "0x02", "device_error_raw": "0x00"}) == "0"
    assert get_code({"device_error_raw": "0x01"}) is None
    assert get_code({"error_info_raw": "0x02"}) is None


def test_combined_error_sensor_exposes_localized_error_details_and_all_extras():
    catalogue_path = (
        ROOT / "error_codes" / "Ferroli" / "bluehelix_hitech_rrt_c.json"
    )
    catalogues = json.loads(catalogue_path.read_text(encoding="utf-8"))
    assert catalogues["name"] == "Bluehelix Hitech Rrt C"
    assert set(catalogues) == {"name", "en", "es", "it", "el", "pl", "ro"}
    expected_codes = set(catalogues["en"]["codes"])
    assert len(expected_codes) == 51
    for locale, catalogue in catalogues.items():
        if locale == "name":
            continue
        assert catalogue["codes"]
        assert "A01" in catalogue["codes"]
        assert len(catalogue["extras"]) == 3
        for details in catalogue["codes"].values():
            assert details["anomaly"]
            assert details["causes"]
            assert "extras" not in details
            for cause in details["causes"]:
                assert cause["cause"]
                assert isinstance(cause["solutions"], list)

    sensor_tree = ast.parse((ROOT / "sensor.py").read_text())
    attribute_helper = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_boiler_error_attributes"
    )
    error_code_helper = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_boiler_error_code"
    )
    codec_tree = ast.parse((ROOT / "codec.py").read_text())
    error_parser = next(
        node
        for node in codec_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "parse_boiler_error"
    )
    attribution = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "ERROR_CODE_ATTRIBUTION"
            for target in node.targets
        )
    )
    attribution_helper = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "_localized_error_code_attribution"
    )
    sensor_class = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRawDiagnosticSensor"
    )
    initializer = next(
        node
        for node in sensor_class.body
        if isinstance(node, ast.FunctionDef) and node.name == "__init__"
    )
    update = next(
        node
        for node in sensor_class.body
        if isinstance(node, ast.FunctionDef) and node.name == "_handle_update"
    )
    namespace = {
        "DOMAIN": "ferroli_connect",
        "boiler_device_info": lambda hass, device: {},
        "_boiler_error_code": None,
        "_boiler_error_attributes": None,
        "_localized_error_code_attribution": None,
        "update_boiler_error_repair": lambda *args: repair_calls.append(args),
    }
    repair_calls = []
    exec(
        compile(
            ast.Module(
                body=[
                    attribution,
                    error_parser,
                    error_code_helper,
                    attribution_helper,
                    attribute_helper,
                    initializer,
                ],
                type_ignores=[],
            ),
            str(ROOT / "sensor.py"),
            "exec",
        ),
        namespace,
    )
    namespace.update({"callback": lambda function: function})
    exec(
        compile(
            ast.Module(body=[update], type_ignores=[]), str(ROOT / "sensor.py"), "exec"
        ),
        namespace,
    )

    class Entity:
        state_key = "combined_error_code"
        hass = types.SimpleNamespace(config=types.SimpleNamespace(language="it-IT"))

        def async_write_ha_state(self):
            pass

    entity = Entity()
    hass = types.SimpleNamespace(
        data={"ferroli_connect": {"entry": object()}},
        config=types.SimpleNamespace(language="it-IT"),
    )
    entry = types.SimpleNamespace(entry_id="entry", data={"device": {"slug": "boiler"}})
    namespace["__init__"](
        entity,
        hass,
        entry,
        "combined_error_code",
        "combined_error_code",
        "combined_error_code",
        catalogues,
    )
    assert entity._attr_attribution == (
        "L'accuratezza di queste informazioni non è garantita; consulta "
        "sempre il manuale ufficiale della caldaia."
    )
    expected_attribution = {
        "en": "The accuracy of this information is not guaranteed; always consult the boiler's official manual.",
        "es": "La precisión de esta información no está garantizada; consulta siempre el manual oficial de la caldera.",
        "it": "L'accuratezza di queste informazioni non è garantita; consulta sempre il manuale ufficiale della caldaia.",
        "fr": "L'exactitude de ces informations n'est pas garantie; consultez toujours le manuel officiel de la chaudière.",
        "el": "Η ακρίβεια αυτών των πληροφοριών δεν είναι εγγυημένη· να συμβουλεύεστε πάντα το επίσημο εγχειρίδιο του λέβητα.",
        "pl": "Dokładność tych informacji nie jest zagwarantowana; zawsze korzystaj z oficjalnej instrukcji kotła.",
        "ro": "Exactitatea acestor informații nu este garantată; consultați întotdeauna manualul oficial al centralei.",
    }
    get_attribution = namespace["_localized_error_code_attribution"]
    for locale, expected in expected_attribution.items():
        assert get_attribution(locale) == expected
    raw_entity = types.SimpleNamespace()
    namespace["__init__"](
        raw_entity,
        hass,
        entry,
        "device_error_raw",
        "device_error_raw",
        "device_error_raw",
        catalogues,
    )
    assert not hasattr(raw_entity, "_attr_attribution")
    namespace["_handle_update"](
        entity, {"error_info_raw": "0x02", "device_error_raw": "0x00"}
    )
    assert entity._attr_native_value == "0"
    assert entity._attr_available
    assert entity._attr_extra_state_attributes is None
    namespace["_handle_update"](
        entity, {"error_info_raw": "0x02", "device_error_raw": "0x01"}
    )
    assert entity._attr_native_value == "A01"
    assert repair_calls[-1][2:4] == (
        "A01",
        entity._attr_extra_state_attributes,
    )
    italian_code = catalogues["it"]["codes"]["A01"]
    italian_definitions = catalogues["it"]["definitions"]
    assert entity._attr_extra_state_attributes == {
        "anomaly": italian_code["anomaly"],
        "causes": [
            {
                italian_definitions["cause"]: cause["cause"],
                italian_definitions["solution"]: cause["solutions"],
            }
            for cause in italian_code["causes"]
        ],
        "extras": catalogues["it"]["extras"],
    }

    get_attributes = namespace["_boiler_error_attributes"]
    for locale in ("en", "es", "it", "el", "pl", "ro", "ell", "pol"):
        details = get_attributes("A01", locale, catalogues)
        catalogue_locale = {"ell": "el", "pol": "pl"}.get(locale, locale)
        catalogue = catalogues[catalogue_locale]
        code = catalogue["codes"]["A01"]
        definitions = catalogue["definitions"]
        assert details["anomaly"] == code["anomaly"]
        assert details["causes"] == [
            {
                definitions["cause"]: cause["cause"],
                definitions["solution"]: cause["solutions"],
            }
            for cause in code["causes"]
        ]
        assert details["extras"] == catalogue["extras"]
    new_catalogues = json.loads(
        (
            ROOT
            / "error_codes"
            / "Ferroli"
            / "bluehelix_hitech_b_34_k_50.json"
        ).read_text(
            encoding="utf-8"
        )
    )
    assert set(new_catalogues) == {"name", "en", "es", "it", "pl", "fr"}
    assert all(
        set(catalogue["codes"]) == set(new_catalogues["en"]["codes"])
        for language, catalogue in new_catalogues.items()
        if language != "name"
    )
    french = get_attributes("A01", "fr-FR", new_catalogues)
    french_code = new_catalogues["fr"]["codes"]["A01"]
    french_definitions = new_catalogues["fr"]["definitions"]
    assert french["anomaly"] == french_code["anomaly"]
    assert french["causes"][0] == {
        french_definitions["cause"]: french_code["causes"][0]["cause"],
        french_definitions["solution"]: french_code["causes"][0]["solutions"],
    }
    assert get_attributes("UNKNOWN", "it", catalogues) is None
    assert get_attributes("A01", "it", None) is None


def test_repair_error_description_uses_catalogue_or_localized_generic_text():
    repairs_tree = ast.parse((ROOT / "repairs.py").read_text())
    formatter = next(
        node
        for node in repairs_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_format_error_details"
    )
    generic_details = next(
        node
        for node in repairs_tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "GENERIC_ERROR_DETAILS"
            for target in node.targets
        )
    )
    namespace = {}
    exec(
        compile(
            ast.Module(body=[generic_details, formatter], type_ignores=[]),
            str(ROOT / "repairs.py"),
            "exec",
        ),
        namespace,
    )
    format_details = namespace["_format_error_details"]
    assert "Non è disponibile" in format_details(None, "it-IT")
    assert "Aucune description" in format_details(None, "fr-FR")
    assert "Brak opisu" in format_details(None, "pol")
    assert format_details(
        {
            "anomaly": "Guasto",
            "causes": [{"Causa": "Sensore", "Soluzione": ["Controllare"]}],
            "extras": ["Nota"],
        },
        "it",
    ) == ("Guasto\n\n- **Causa:** Sensore **Soluzione:** Controllare\n\n- Nota")


def test_boiler_error_repair_tracks_active_unknown_and_cleared_codes():
    repairs_tree = ast.parse((ROOT / "repairs.py").read_text())
    formatter = next(
        node
        for node in repairs_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_format_error_details"
    )
    update_repair = next(
        node
        for node in repairs_tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "update_boiler_error_repair"
    )
    generic_details = next(
        node
        for node in repairs_tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "GENERIC_ERROR_DETAILS"
            for target in node.targets
        )
    )
    calls = []

    class FakeIssueRegistry:
        class IssueSeverity:
            ERROR = "error"

        @staticmethod
        def async_create_issue(*args, **kwargs):
            calls.append(("create", args, kwargs))

        @staticmethod
        def async_delete_issue(*args):
            calls.append(("delete", args, {}))

    namespace = {"ir": FakeIssueRegistry, "DOMAIN": "ferroli_connect"}
    exec(
        compile(
            ast.Module(
                body=[generic_details, formatter, update_repair],
                type_ignores=[],
            ),
            str(ROOT / "repairs.py"),
            "exec",
        ),
        namespace,
    )
    hass = object()
    entry = types.SimpleNamespace(entry_id="entry-1")
    update = namespace["update_boiler_error_repair"]
    update(hass, entry, "F99", None, "it", False)
    kind, args, kwargs = calls[-1]
    assert kind == "create"
    assert args[:3] == (hass, "ferroli_connect", "boiler_error_entry-1")
    assert kwargs["config_entry_id"] == "entry-1"
    assert kwargs["is_fixable"] is True
    assert kwargs["severity"] == "error"
    assert kwargs["translation_placeholders"]["error_code"] == "F99"
    assert "Non è disponibile" in kwargs["translation_placeholders"]["error_details"]
    assert kwargs["data"]["has_model_catalogue"] is False

    update(hass, entry, "0", None, "it", False)
    assert calls[-1] == (
        "delete",
        (hass, "ferroli_connect", "boiler_error_entry-1"),
        {},
    )


def test_error_code_repair_translations_and_readme_disclaimers():
    base = json.loads((ROOT / "strings.json").read_text(encoding="utf-8"))
    official_manual = {
        "en": "official boiler manual",
        "es": "manual oficial",
        "it": "manuale ufficiale",
        "fr": "manuel officiel",
        "el": "επίσημο εγχειρίδιο",
        "pl": "oficjalnej instrukcji",
        "ro": "manualul oficial",
    }
    for locale in ("en", "es", "it", "fr", "el", "pl", "ro"):
        translation = json.loads(
            (ROOT / "translations" / f"{locale}.json").read_text(encoding="utf-8")
        )
        assert translation["issues"].keys() == base["issues"].keys()
        repair_text = json.dumps(translation["issues"], ensure_ascii=False).lower()
        assert official_manual[locale] in repair_text
        assert "error_details" in repair_text
    readme = (ROOT.parents[1] / "README.md").read_text(encoding="utf-8").lower()
    assert "official manual" in readme
    assert "respective owners" in readme
    french_readme = (
        (ROOT.parents[1] / "README.fr.md").read_text(encoding="utf-8").lower()
    )
    assert "manuel officiel" in french_readme
    assert "propriétaires respectifs" in french_readme

    labels = {
        "en": ("Fault", "Cause / Solution", "Additional Information"),
        "es": ("Anomalía", "Causa / Solución", "Información Adicional"),
        "it": ("Anomalia", "Causa / Soluzione", "Informazioni Aggiuntive"),
        "fr": ("Anomalie", "Cause / Solution", "Informations Supplémentaires"),
        "el": ("Βλάβη", "Αιτία / Λύση", "Πρόσθετες Πληροφορίες"),
        "pl": ("Usterka", "Przyczyna / Rozwiązanie", "Dodatkowe Informacje"),
        "ro": ("Anomalie", "Cauză / Soluţie", "Informații Suplimentare"),
    }
    for locale, expected in labels.items():
        translation = json.loads(
            (ROOT / "translations" / f"{locale}.json").read_text(encoding="utf-8")
        )
        attributes = translation["entity"]["sensor"]["combined_error_code"][
            "state_attributes"
        ]
        assert (
            tuple(attributes[key]["name"] for key in ("anomaly", "causes", "extras"))
            == expected
        )


def test_error_code_details_follow_available_locales_codes_and_extras():
    sensor_tree = ast.parse((ROOT / "sensor.py").read_text())
    attribute_helper = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_boiler_error_attributes"
    )
    namespace = {}
    exec(
        compile(
            ast.Module(body=[attribute_helper], type_ignores=[]),
            str(ROOT / "sensor.py"),
            "exec",
        ),
        namespace,
    )
    catalogues = {
        "en": {
            "definitions": {"cause": "Cause", "solution": "Solution"},
            "codes": {
                "A01": {
                    "anomaly": "English fault",
                    "causes": [{"cause": "English cause", "solutions": ["Fix"]}],
                }
            },
            "extras": ["English note"],
        },
        "it": {
            "definitions": {"cause": "Causa", "solution": "Soluzione"},
            "codes": {
                "F02": {
                    "anomaly": "Guasto italiano",
                    "causes": [{"cause": "Causa italiana", "solutions": ["Rimedio"]}],
                }
            },
            "extras": ["Nota uno", "Nota due", "Nota tre", "Nota quattro"],
        },
    }
    get_attributes = namespace["_boiler_error_attributes"]
    assert get_attributes("F02", "it-IT", catalogues) == {
        "anomaly": "Guasto italiano",
        "causes": [{"Causa": "Causa italiana", "Soluzione": ["Rimedio"]}],
        "extras": ["Nota uno", "Nota due", "Nota tre", "Nota quattro"],
    }
    assert get_attributes("A01", "it-IT", catalogues) == {
        "anomaly": "English fault",
        "causes": [{"Cause": "English cause", "Solution": ["Fix"]}],
        "extras": ["English note"],
    }
    assert get_attributes("F02", "fr-FR", {"it": catalogues["it"]}) == {
        "anomaly": "Guasto italiano",
        "causes": [{"Causa": "Causa italiana", "Soluzione": ["Rimedio"]}],
        "extras": ["Nota uno", "Nota due", "Nota tre", "Nota quattro"],
    }
    assert get_attributes("UNKNOWN", "it-IT", catalogues) is None


def test_boiler_error_values_remain_in_state_when_omitted_from_later_packets():
    runtime = (ROOT / "runtime.py").read_text()
    start = runtime.index("async def _record_boiler_packet")
    end = runtime.index("async def control_boiler_setpoint", start)
    record_packet = runtime[start:end]
    assert "self.state.update(update)" in record_packet
    assert 'self.state.pop("device_error_raw"' not in record_packet
    assert 'self.state.pop("error_info_raw"' not in record_packet


def test_rest_pressure_fallback_does_not_overwrite_mqtt_pressure():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    methods = [
        node
        for node in runtime_class.body
        if isinstance(node, ast.AsyncFunctionDef)
        and node.name in {"_record_boiler_packet", "_poll_boiler"}
    ]

    async def stop_poll(_delay):
        runtime._stopped = True

    namespace = {
        "asyncio": types.SimpleNamespace(sleep=stop_poll),
        "decode_boiler_telemetry": lambda _payload: {"water_pressure": 1.8},
        "parse_boiler_points": lambda _payload: {"water_pressure": 0.0},
        "dr": types.SimpleNamespace(
            async_get=lambda _hass: types.SimpleNamespace(
                async_get_or_create=lambda **kwargs: device_updates.append(kwargs)
            )
        ),
        "boiler_device_info": lambda _hass, _device, boiler_info: {
            "model": boiler_info["model"],
            "serial_number": boiler_info["sn"],
            "manufacturer": boiler_info["brand"],
        },
    }
    device_updates = []
    exec(
        compile(
            ast.Module(body=methods, type_ignores=[]), str(ROOT / "runtime.py"), "exec"
        ),
        namespace,
    )

    class Api:
        async def boiler_info(self, _slug):
            return {"brand": "Ferroli", "model": "Bluehelix", "sn": "SN-1"}

        async def boiler_points(self, _slug):
            return {}

    runtime = types.SimpleNamespace(
        hass=object(),
        entry=types.SimpleNamespace(
            entry_id="entry",
            data={"device": {"slug": "gateway"}},
        ),
        _api=Api(),
        _boiler_info=None,
        _boiler_control_waiter=None,
        _mqtt_water_pressure_seen=False,
        _stopped=False,
        state={},
        on_update=lambda _state: None,
    )
    async_lib = asyncio
    async_lib.run(namespace["_record_boiler_packet"](runtime, b"packet"))
    assert runtime.state["water_pressure"] == 1.8
    assert runtime._mqtt_water_pressure_seen
    async_lib.run(namespace["_poll_boiler"](runtime))
    assert runtime.state["water_pressure"] == 1.8
    assert device_updates == [
        {
            "config_entry_id": "entry",
            "model": "Bluehelix",
            "serial_number": "SN-1",
            "manufacturer": "Ferroli",
        }
    ]


def test_documented_metadata_values_are_separate_sensor_sources():
    sensor_tree = ast.parse((ROOT / "sensor.py").read_text())
    declarations = [
        node
        for node in sensor_tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name)
            and target.id
            in {
                "GATEWAY_METADATA_SENSORS",
                "CHILD_METADATA_SENSORS",
                "GATEWAY_VERSION_SENSORS",
                "BOILER_INFO_SENSORS",
            }
            for target in node.targets
        )
    ]
    function = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_metadata_sensor_value"
    )
    device_info_tree = ast.parse((ROOT / "device_info.py").read_text())
    normalize_mac = next(
        node
        for node in device_info_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "normalize_mac_address"
    )
    namespace = {"math": math}
    exec(
        compile(
            ast.Module(body=[normalize_mac], type_ignores=[]),
            str(ROOT / "device_info.py"),
            "exec",
        ),
        namespace,
    )
    exec(
        compile(
            ast.Module(body=declarations + [function], type_ignores=[]),
            str(ROOT / "sensor.py"),
            "exec",
        ),
        namespace,
    )
    gateway_fields = {field for field, _ in namespace["GATEWAY_METADATA_SENSORS"]}
    gateway_version_fields = {
        field for field, _ in namespace["GATEWAY_VERSION_SENSORS"]
    }
    child_fields = {field for field, _ in namespace["CHILD_METADATA_SENSORS"]}
    boiler_fields = {field for field, _ in namespace["BOILER_INFO_SENSORS"]}
    assert {
        "slug",
        "owner_slug",
        "wifiSignal",
        "extra_info",
    } == gateway_fields
    assert not {"name", "online", "version"} & gateway_fields
    assert gateway_version_fields == {
        "mcu_hardware",
        "mcu_protocol",
        "mcu_software",
        "wifi_hardware",
        "wifi_software",
    }
    assert child_fields == {"sdid", "slug"}
    assert "online" not in child_fields
    assert {
        "installation_date",
        "wifi_box_slug",
        "owner_slug",
        "slug",
        "create_time",
    } <= boiler_fields
    assert "wifi_box_code" not in boiler_fields
    assert not {"brand", "model", "sn"} & boiler_fields
    assert not {"city_id", "timezone"} & boiler_fields

    translation_keys = {
        translation_key
        for field_group in (
            namespace["GATEWAY_METADATA_SENSORS"],
            namespace["GATEWAY_VERSION_SENSORS"],
            namespace["CHILD_METADATA_SENSORS"],
            namespace["BOILER_INFO_SENSORS"],
        )
        for _, translation_key in field_group
    }
    for locale in ("en", "es", "it", "fr", "el", "pl", "ro"):
        translations = json.loads(
            (ROOT / "translations" / f"{locale}.json").read_text(encoding="utf-8")
        )
        assert translation_keys <= set(translations["entity"]["sensor"])
        assert {"gateway_online", "gateway_is_active", "child_device_online"} <= set(
            translations["entity"]["binary_sensor"]
        )
        assert "gateway_name" not in translations["entity"]["sensor"]
        assert "gateway_version" not in translations["entity"]["sensor"]
        assert not {
            "gateway_device_code",
            "gateway_mac_address",
            "gateway_product_code",
        } & set(translations["entity"]["sensor"])

    get_value = namespace["_metadata_sensor_value"]
    assert get_value({"name": "Gateway"}, "name") == "Gateway"
    assert (
        get_value({"mac_address": "aabbccddeeff"}, "mac_address") == "AA:BB:CC:DD:EE:FF"
    )
    assert (
        get_value({"mac_address": "aa:bb:cc:dd:ee:ff"}, "mac_address")
        == "AA:BB:CC:DD:EE:FF"
    )
    assert get_value({"mac_address": "not-a-mac"}, "mac_address") is None
    assert get_value({"wifiSignal": -62}, "wifiSignal") == -62
    assert get_value({"wifiSignal": "-62"}, "wifiSignal") == -62.0
    assert get_value({"wifiSignal": "unknown"}, "wifiSignal") is None
    assert get_value({"wifiSignal": True}, "wifiSignal") is None
    assert get_value({"extra_info": {"region": "eu"}}, "extra_info") == "region"
    assert (
        get_value({"extra_info": {"site_id": "private value"}}, "extra_info")
        == "site_id"
    )
    assert "private value" not in get_value(
        {"extra_info": {"site_id": "private value"}}, "extra_info"
    )
    assert get_value({"sn": "boiler-serial"}, "sn") == "boiler-serial"


def test_selected_metadata_sensors_are_disabled_by_default():
    sensor_tree = ast.parse((ROOT / "sensor.py").read_text())
    declarations = [
        node
        for node in sensor_tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name)
            and target.id
            in {
                "CHILD_METADATA_SENSORS",
                "GATEWAY_METADATA_SENSORS",
                "GATEWAY_VERSION_SENSORS",
                "BOILER_INFO_SENSORS",
                "DISABLED_BY_DEFAULT_METADATA_SENSORS",
            }
            for target in node.targets
        )
    ]
    sensor_class = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliMetadataSensor"
    )
    namespace = {
        "SensorEntity": object,
        "EntityCategory": types.SimpleNamespace(DIAGNOSTIC="diagnostic"),
        "SensorDeviceClass": types.SimpleNamespace(SIGNAL_STRENGTH="signal_strength"),
        "SIGNAL_STRENGTH_DECIBELS_MILLIWATT": "dBm",
        "SensorStateClass": types.SimpleNamespace(MEASUREMENT="measurement"),
        "DOMAIN": "ferroli_connect",
        "callback": lambda function: function,
        "gateway_device_info": lambda device: {},
        "boiler_device_info": lambda hass, device: {},
        "secondary_device_info": lambda hass, device, child: {},
    }
    exec(
        compile(
            ast.Module(body=declarations + [sensor_class], type_ignores=[]),
            str(ROOT / "sensor.py"),
            "exec",
        ),
        namespace,
    )
    hass = types.SimpleNamespace(data={"ferroli_connect": {"entry": object()}})
    entry = types.SimpleNamespace(
        entry_id="entry", data={"device": {"slug": "gateway"}}
    )
    sensor_descriptions = [
        (field, translation_key, "child")
        for field, translation_key in namespace["CHILD_METADATA_SENSORS"]
    ] + [
        (field, translation_key, source_key)
        for field_group, source_key in (
            (namespace["GATEWAY_METADATA_SENSORS"], "gateway"),
            (namespace["GATEWAY_VERSION_SENSORS"], "gateway_version"),
            (namespace["BOILER_INFO_SENSORS"], "boiler_info"),
        )
        for field, translation_key in field_group
    ]
    disabled = {
        "gateway_wifi_signal",
        "gateway_mcu_hardware",
        "gateway_mcu_protocol",
        "gateway_mcu_software",
        "gateway_wifi_hardware",
        "gateway_wifi_software",
        "gateway_extra_info",
        "gateway_slug",
        "gateway_owner_slug",
        "boiler_owner_slug",
        "boiler_slug",
        "boiler_wifi_box_slug",
        "boiler_installation_date",
        "boiler_create_time",
        "child_device_sdid",
        "child_device_slug",
    }
    for field, translation_key, source_key in sensor_descriptions:
        entity = namespace["FerroliMetadataSensor"](
            hass,
            entry,
            source_key,
            field,
            translation_key,
            {"sdid": "id", "slug": "slug"},
        )
        assert getattr(entity, "_attr_entity_registry_enabled_default", True) == (
            translation_key not in disabled
        )


def test_gateway_info_uses_the_documented_device_endpoint():
    api_tree = ast.parse((ROOT / "api.py").read_text())
    api_class = next(
        node
        for node in api_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliApi"
    )
    method = next(
        node
        for node in api_class.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "gateway_info"
    )
    namespace = {"quote": quote}
    exec(
        compile(
            ast.Module(body=[method], type_ignores=[]), str(ROOT / "api.py"), "exec"
        ),
        namespace,
    )
    client = types.SimpleNamespace(
        request=AsyncMock(return_value={"wifiSignal": "-48"})
    )
    result = asyncio.run(namespace["gateway_info"](client, "user/slug", "gateway 1"))
    assert result == {"wifiSignal": "-48"}
    client.request.assert_awaited_once_with(
        "GET", "api/users/user%2Fslug/devices/gateway%201"
    )


def test_gateway_wifi_poll_updates_metadata_state():
    runtime_tree = ast.parse((ROOT / "runtime.py").read_text())
    runtime_class = next(
        node
        for node in runtime_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliRuntime"
    )
    method = next(
        node
        for node in runtime_class.body
        if isinstance(node, ast.AsyncFunctionDef)
        and node.name == "_poll_gateway_metadata"
    )

    async def stop_poll(_delay):
        runtime._stopped = True

    namespace = {"asyncio": types.SimpleNamespace(sleep=stop_poll)}
    exec(
        compile(
            ast.Module(body=[method], type_ignores=[]), str(ROOT / "runtime.py"), "exec"
        ),
        namespace,
    )

    class Api:
        async def gateway_info(self, _user_slug, _device_slug):
            return {
                "wifiSignal": "-48",
                "version": {"mcu_software": "MCU02106", "wifi_software": "WIFI1295"},
            }

    updates = []
    runtime = types.SimpleNamespace(
        entry=types.SimpleNamespace(
            data={"user_slug": "user", "device": {"slug": "gateway"}}
        ),
        _api=Api(),
        _stopped=False,
        state={},
        on_update=lambda state: updates.append(state),
    )
    asyncio.run(namespace["_poll_gateway_metadata"](runtime))
    assert runtime.state["gateway_wifi_signal"] == "-48"
    assert runtime.state["gateway_version"] == {
        "mcu_software": "MCU02106",
        "wifi_software": "WIFI1295",
    }
    assert updates[-1]["gateway_wifi_signal"] == "-48"
    assert updates[-1]["gateway_version"]["mcu_software"] == "MCU02106"


def test_gateway_wifi_sensor_is_numeric_measurement_and_accepts_live_value():
    sensor_tree = ast.parse((ROOT / "sensor.py").read_text())
    metadata_sensor = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliMetadataSensor"
    )
    helper = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_metadata_sensor_value"
    )
    namespace = {
        "SensorEntity": object,
        "EntityCategory": types.SimpleNamespace(DIAGNOSTIC="diagnostic"),
        "SensorDeviceClass": types.SimpleNamespace(SIGNAL_STRENGTH="signal_strength"),
        "SensorStateClass": types.SimpleNamespace(MEASUREMENT="measurement"),
        "SIGNAL_STRENGTH_DECIBELS_MILLIWATT": "dBm",
        "DOMAIN": "ferroli_connect",
        "DISABLED_BY_DEFAULT_METADATA_SENSORS": frozenset(
            {
                "gateway_wifi_signal",
                "gateway_mcu_hardware",
                "gateway_mcu_protocol",
                "gateway_mcu_software",
                "gateway_wifi_hardware",
                "gateway_wifi_software",
                "gateway_extra_info",
                "gateway_slug",
                "gateway_owner_slug",
                "boiler_owner_slug",
                "boiler_slug",
                "boiler_wifi_box_slug",
                "child_device_sdid",
                "child_device_slug",
            }
        ),
        "callback": lambda function: function,
        "boiler_device_info": lambda hass, device: {},
        "gateway_device_info": lambda device: {},
        "secondary_device_info": lambda hass, device, child: {},
        "json": json,
        "math": math,
    }
    exec(
        compile(
            ast.Module(body=[helper, metadata_sensor], type_ignores=[]),
            str(ROOT / "sensor.py"),
            "exec",
        ),
        namespace,
    )
    hass = types.SimpleNamespace(data={"ferroli_connect": {"entry": object()}})
    entry = types.SimpleNamespace(
        entry_id="entry", data={"device": {"slug": "gateway"}}
    )
    entity = namespace["FerroliMetadataSensor"](
        hass, entry, "gateway", "wifiSignal", "gateway_wifi_signal", {}
    )
    entity.async_write_ha_state = lambda: None
    assert entity._attr_device_class == "signal_strength"
    assert entity._attr_native_unit_of_measurement == "dBm"
    assert entity._attr_state_class == "measurement"
    entity._handle_update({"gateway_wifi_signal": "-48"})
    assert entity._attr_available
    assert entity._attr_native_value == -48.0


def test_gateway_version_fields_are_exposed_as_individual_sensors():
    sensor_tree = ast.parse((ROOT / "sensor.py").read_text())
    declarations = [
        node
        for node in sensor_tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "GATEWAY_VERSION_SENSORS"
            for target in node.targets
        )
    ]
    helper = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_metadata_sensor_value"
    )
    sensor_class = next(
        node
        for node in sensor_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliMetadataSensor"
    )
    namespace = {
        "SensorEntity": object,
        "EntityCategory": types.SimpleNamespace(DIAGNOSTIC="diagnostic"),
        "SensorDeviceClass": types.SimpleNamespace(SIGNAL_STRENGTH="signal_strength"),
        "SIGNAL_STRENGTH_DECIBELS_MILLIWATT": "dBm",
        "SensorStateClass": types.SimpleNamespace(MEASUREMENT="measurement"),
        "DOMAIN": "ferroli_connect",
        "DISABLED_BY_DEFAULT_METADATA_SENSORS": frozenset(
            {
                "gateway_wifi_signal",
                "gateway_mcu_hardware",
                "gateway_mcu_protocol",
                "gateway_mcu_software",
                "gateway_wifi_hardware",
                "gateway_wifi_software",
                "gateway_extra_info",
                "gateway_slug",
                "gateway_owner_slug",
                "boiler_owner_slug",
                "boiler_slug",
                "boiler_wifi_box_slug",
                "child_device_sdid",
                "child_device_slug",
            }
        ),
        "callback": lambda function: function,
        "gateway_device_info": lambda device: {},
        "boiler_device_info": lambda hass, device: {},
        "secondary_device_info": lambda hass, device, child: {},
        "json": json,
        "math": math,
    }
    exec(
        compile(
            ast.Module(body=declarations + [helper, sensor_class], type_ignores=[]),
            str(ROOT / "sensor.py"),
            "exec",
        ),
        namespace,
    )
    version = {
        "mcu_hardware": "00000003",
        "mcu_protocol": "00000001",
        "mcu_software": "MCU02106",
        "wifi_hardware": "XXEMW110",
        "wifi_software": "WIFI1295",
    }
    hass = types.SimpleNamespace(data={"ferroli_connect": {"entry": object()}})
    entry = types.SimpleNamespace(
        entry_id="entry", data={"device": {"slug": "gateway"}}
    )
    values = {}
    for field, translation_key in namespace["GATEWAY_VERSION_SENSORS"]:
        entity = namespace["FerroliMetadataSensor"](
            hass, entry, "gateway_version", field, translation_key, version
        )
        entity.async_write_ha_state = lambda: None
        entity._handle_update({})
        values[translation_key] = entity._attr_native_value
        assert entity._attr_available
        entity._handle_update(
            {"gateway_version": {field: f"live-{field}"}}
        )
        assert entity._attr_native_value == f"live-{field}"
    assert values == {
        "gateway_mcu_hardware": "00000003",
        "gateway_mcu_protocol": "00000001",
        "gateway_mcu_software": "MCU02106",
        "gateway_wifi_hardware": "XXEMW110",
        "gateway_wifi_software": "WIFI1295",
    }


def test_boolean_gateway_and_secondary_metadata_are_binary_sensors():
    binary_tree = ast.parse((ROOT / "binary_sensor.py").read_text())
    helper = next(
        node
        for node in binary_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_metadata_boolean_value"
    )
    binary_class = next(
        node
        for node in binary_tree.body
        if isinstance(node, ast.ClassDef) and node.name == "FerroliMetadataBinarySensor"
    )
    namespace = {
        "BinarySensorEntity": object,
        "BinarySensorDeviceClass": types.SimpleNamespace(CONNECTIVITY="connectivity"),
        "EntityCategory": types.SimpleNamespace(DIAGNOSTIC="diagnostic"),
        "DOMAIN": "ferroli_connect",
        "callback": lambda function: function,
    }
    exec(
        compile(
            ast.Module(body=[helper, binary_class], type_ignores=[]),
            str(ROOT / "binary_sensor.py"),
            "exec",
        ),
        namespace,
    )
    assert namespace["_metadata_boolean_value"](True) is True
    assert namespace["_metadata_boolean_value"]("false") is False
    assert namespace["_metadata_boolean_value"]("unknown") is None

    hass = types.SimpleNamespace(data={"ferroli_connect": {"entry": object()}})
    entry = types.SimpleNamespace(
        entry_id="entry", data={"device": {"slug": "gateway"}}
    )
    entity = namespace["FerroliMetadataBinarySensor"](
        hass,
        entry,
        "gateway",
        "online",
        "gateway_online",
        {"online": "false"},
        {},
    )
    entity.async_write_ha_state = lambda: None
    assert entity._attr_device_class == "connectivity"
    entity._handle_update({})
    assert entity._attr_available
    assert entity._attr_is_on is False
    entity._handle_update({"gateway_online": True})
    assert entity._attr_is_on is True


def test_gateway_contains_boiler_heating_and_acs_with_secondary_children():
    device_info_tree = ast.parse((ROOT / "device_info.py").read_text())
    functions = [
        node for node in device_info_tree.body if isinstance(node, ast.FunctionDef)
    ]
    gateway_identifier = ("ferroli_connect", "sample_gateway")
    heating_identifier = ("ferroli_connect", "sample")
    registry = types.SimpleNamespace(
        devices=[
            types.SimpleNamespace(id="gateway-id", identifiers={gateway_identifier}),
            types.SimpleNamespace(id="heating-id", identifiers={heating_identifier}),
        ]
    )
    hass = object()
    namespace = {
        "DOMAIN": "ferroli_connect",
        "dr": types.SimpleNamespace(
            CONNECTION_NETWORK_MAC="mac",
            async_get=lambda actual_hass: registry,
        ),
    }
    exec(
        compile(
            ast.Module(body=functions, type_ignores=[]),
            str(ROOT / "device_info.py"),
            "exec",
        ),
        namespace,
    )
    device = {
        "slug": "sample",
        "name": "Ferroli Gateway",
        "device_code": "gateway-serial",
        "product_code": "gateway-model",
        "mac_address": "aabbccddeeff",
    }
    gateway = namespace["gateway_device_info"](device)
    boiler = namespace["boiler_device_info"](hass, device)
    boiler_with_api_info = namespace["boiler_device_info"](
        hass, device, {"brand": "Ferroli", "model": "Bluehelix", "sn": "SN-1"}
    )
    heating = namespace["heating_device_info"](hass, device)
    acs = namespace["domestic_hot_water_device_info"](hass, device)
    secondary = namespace["secondary_device_info"](
        hass,
        device,
        {
            "sdid": "thermostat-1",
            "name": "Living room",
            "code": "CHILD-1",
            "version": "1.2.3",
        },
    )
    assert gateway == {
        "identifiers": {gateway_identifier},
        "manufacturer": "Ferroli",
        "translation_key": "gateway",
        "serial_number": "gateway-serial",
        "model": "gateway-model",
        "connections": {("mac", "AA:BB:CC:DD:EE:FF")},
    }
    assert "name" not in gateway
    assert boiler == {
        "identifiers": {("ferroli_connect", "sample_boiler")},
        "translation_key": "boiler",
        "manufacturer": "Ferroli",
        "via_device_id": "gateway-id",
    }
    assert boiler_with_api_info == {
        **boiler,
        "manufacturer": "Ferroli",
        "model": "Bluehelix",
        "serial_number": "SN-1",
    }
    assert heating["identifiers"] == {("ferroli_connect", "sample")}
    assert heating["via_device_id"] == "gateway-id"
    assert heating["translation_key"] == "heating"
    assert acs["identifiers"] == {("ferroli_connect", "sample_dhw")}
    assert acs["via_device_id"] == "gateway-id"
    assert acs["translation_key"] == "domestic_hot_water"
    assert secondary["identifiers"] == {("ferroli_connect", "sample_thermostat-1")}
    assert secondary["via_device_id"] == "heating-id"
    assert secondary["translation_key"] == "thermostat_named"
    assert secondary["translation_placeholders"] == {"name": "Living room"}
    assert secondary["serial_number"] == "CHILD-1"
    assert secondary["sw_version"] == "1.2.3"


def test_weekly_program_panel_title_uses_home_assistant_language():
    frontend_tree = ast.parse((ROOT / "frontend.py").read_text())
    title_mapping = next(
        node
        for node in frontend_tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "_PANEL_TITLES"
            for target in node.targets
        )
    )
    title_helper = next(
        node
        for node in frontend_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_localized_panel_title"
    )
    namespace = {}
    exec(
        compile(
            ast.Module(body=[title_mapping, title_helper], type_ignores=[]),
            str(ROOT / "frontend.py"),
            "exec",
        ),
        namespace,
    )
    localize = namespace["_localized_panel_title"]
    assert localize("en") == "Connect Schedule"
    assert localize("es") == "Connect Prog."
    assert localize("it-IT") == "Connect Prog."
    assert localize("ell") == "Connect Πρόγρ."
    assert localize("pl") == "Connect Prog."
    assert localize("ro") == "Connect Prog."
    assert localize("unknown") == "Connect Schedule"
    frontend_source = (ROOT / "frontend.py").read_text()
    assert (
        "sidebar_title=_localized_panel_title(hass.config.language)" in frontend_source
    )


def test_translated_interface_uses_schedule_without_weekly_wording():
    paths = [ROOT / "strings.json", *sorted((ROOT / "translations").glob("*.json"))]
    weekly_terms = re.compile(
        r"\bweekly\b|settiman|semanal|εβδομαδια|tygodni|săptămân|saptaman",
        re.IGNORECASE,
    )

    def string_values(value):
        if isinstance(value, dict):
            for nested in value.values():
                yield from string_values(nested)
        elif isinstance(value, list):
            for nested in value:
                yield from string_values(nested)
        elif isinstance(value, str):
            yield value

    for path in paths:
        translations = json.loads(path.read_text(encoding="utf-8"))
        assert not any(
            weekly_terms.search(text) for text in string_values(translations)
        ), path.name


def test_room_thermostat_api_is_read_only_and_sensors_are_separate():
    api = (ROOT / "api.py").read_text()
    assert '"GET", path' in api
    assert (
        "thermostat_points" in api
        and "thermostat_points" in (ROOT / "runtime.py").read_text()
    )
    sensor = (ROOT / "sensor.py").read_text()
    assert '"room_temperature"' in sensor
    assert '"room_target_temperature"' not in sensor
    assert '"room_base_target_temperature"' not in sensor
    assert '"room_override_target_temperature"' not in sensor
    runtime = (ROOT / "runtime.py").read_text()
    assert "control_thermostat" in runtime
    assert "readback did not confirm" not in runtime
    assert '"heating_modulation"' in sensor
    assert 'elif state_key == "heating_modulation"' in sensor
    assert (
        sensor.count("self._attr_device_info = boiler_device_info(hass, device)") == 4
    )
    assert 'elif state_key == "current_temperature"' in sensor
    assert "child_state = thermostats.get(self.child_sdid, {})" in sensor
    assert "class FerroliMetadataSensor(SensorEntity)" in sensor
    assert "GATEWAY_METADATA_SENSORS" in sensor
    assert "CHILD_METADATA_SENSORS" in sensor
    assert "BOILER_INFO_SENSORS" in sensor
    assert "self._attr_device_info = heating_device_info(hass, device)" in sensor
    assert (
        "self._attr_device_info = domestic_hot_water_device_info(hass, device)"
        in sensor
    )
    assert "self._attr_device_info = gateway_device_info(device)" in sensor
    assert (
        "self._attr_device_info = secondary_device_info(hass, device, source)" in sensor
    )
    assert "PERCENTAGE" in (ROOT / "sensor.py").read_text()


def test_logical_heating_and_acs_devices_preserve_entity_ids():
    sensor = (ROOT / "sensor.py").read_text()
    climate = (ROOT / "climate.py").read_text()
    binary = (ROOT / "binary_sensor.py").read_text()
    device_info = (ROOT / "device_info.py").read_text()
    assert "BinarySensorDeviceClass.HEAT" in binary
    assert "BinarySensorDeviceClass.PROBLEM" in binary
    assert '"burner_active"' in binary
    assert '"dhw_active"' in binary
    assert "_boiler_error" in binary
    assert "None, domestic_hot_water_device_info(hass, device)" in " ".join(
        binary.split()
    )
    assert "_attr_name = None" in binary
    assert '_attr_icon = "mdi:water-boiler"' in binary
    assert '"translation_key": "heating"' in device_info
    assert '_attr_translation_key = "room_thermostat"' in climate
    assert "heating_device_info(hass, device)" in binary
    assert '"translation_key": "domestic_hot_water"' in device_info
    assert "domestic_hot_water_device_info(hass, device)" in sensor
    assert "f\"{device.get('slug')}_dhw\"" in device_info
    assert "f\"{device.get('slug')}_{unique_suffix}\"" in sensor
    assert "if child_count == 1" in climate
    assert "f\"{device.get('slug')}_{self.sdid}_heating\"" in climate
    assert "f\"{entry.data['device'].get('slug')}_{unique_suffix}\"" in binary
    icons = json.loads((ROOT / "icons.json").read_text())
    assert (
        icons["entity"]["binary_sensor"]["heating_active"]["default"] == "mdi:radiator"
    )
    assert "domestic_hot_water_active" not in icons["entity"]["binary_sensor"]
    assert "burner_active" not in icons["entity"]["binary_sensor"]
    assert '"via_device_id"' in device_info


def test_boiler_error_binary_compares_untrimmed_code_to_zero_code():
    binary_tree = ast.parse((ROOT / "binary_sensor.py").read_text())
    function = next(
        node
        for node in binary_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_boiler_error_active"
    )
    codec_tree = ast.parse((ROOT / "codec.py").read_text())
    error_parser = next(
        node
        for node in codec_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "parse_boiler_error"
    )
    namespace = {}
    exec(
        compile(
            ast.Module(body=[error_parser, function], type_ignores=[]),
            str(ROOT / "binary_sensor.py"),
            "exec",
        ),
        namespace,
    )
    is_error = namespace["_boiler_error_active"]
    assert is_error({"error_info_raw": "0x00", "device_error_raw": "0x00"}) is False
    assert is_error({"error_info_raw": "0x02", "device_error_raw": "0x01"}) is True
    assert is_error({"error_info_raw": "0x00"}) is None


def test_legacy_thermostat_cleanup_is_guarded_and_runs_after_setup():
    setup = (ROOT / "__init__.py").read_text()
    assert "async_remove_device(device.id)" in setup
    assert "async_get_device(" not in setup
    assert "for device in device_registry.devices" in setup
    assert "config_entry_id=entry.entry_id" in setup
    assert setup.index("async_get_or_create(") < setup.index(
        "async_forward_entry_setups"
    )
    assert setup.index("async_forward_entry_setups(entry, platforms)") < setup.index(
        "_async_remove_legacy_thermostat(hass, entry)"
    )
    assert 'device_data.get("child_devices")' in setup
    assert "len(children) != 1" in setup
    assert (
        'child.get("sdid")' in setup and 'isinstance(child.get("sdid"), str)' in setup
    )
    assert "device.identifiers == {identifier}" in setup
    assert "if len(candidates) != 1" in setup
    assert 'device.name == "Termostato" or device.name_by_user == "Termostato"' in setup
    assert "device.config_entry_id not in (None, entry.entry_id)" in setup
    assert "entity.device_id == device.id" in setup


def test_saved_override_sensor_is_read_only_and_cleared_on_poll_failure():
    sensor = (ROOT / "sensor.py").read_text()
    runtime = (ROOT / "runtime.py").read_text()
    assert '"room_override_target_temperature"' not in sensor
    assert ".publish(" not in sensor
    assert "self._set_thermostat_state(sdid, None)" in runtime
    assert '"thermostats"' in runtime


def test_legacy_thermostat_cleanup_behavior():
    class Registry:
        def __init__(self, devices):
            self.devices = devices
            self.removed = []

        def async_remove_device(self, device_id):
            self.removed.append(device_id)

    class Device:
        id = "legacy"
        identifiers = {("ferroli_connect", "child-sdid")}
        name = "Termostato"
        name_by_user = None
        config_entry_id = None

    class Entry:
        entry_id = "current-entry"
        data = {"device": {"child_devices": [{"sdid": "child-sdid"}]}}

    def invoke(
        device=None, entities=(), children=None, extra_devices=(), owner="current-entry"
    ):
        device = device or Device()
        device.config_entry_id = owner
        registry = Registry([device, *extra_devices])
        entity_registry = types.SimpleNamespace(
            entities={str(i): entity for i, entity in enumerate(entities)}
        )
        dr_module = types.ModuleType("homeassistant.helpers.device_registry")
        dr_module.async_get = lambda hass: registry
        er_module = types.ModuleType("homeassistant.helpers.entity_registry")
        er_module.async_get = lambda hass: entity_registry
        hass_helpers = types.ModuleType("homeassistant.helpers")
        hass_helpers.device_registry = dr_module
        hass_helpers.entity_registry = er_module
        hass_helpers.config_validation = types.SimpleNamespace(
            config_entry_only_config_schema=lambda domain: object()
        )
        ha_typing = types.ModuleType("homeassistant.helpers.typing")
        ha_typing.ConfigType = dict
        dispatcher = types.ModuleType("homeassistant.helpers.dispatcher")
        dispatcher.async_dispatcher_send = lambda *args: None
        config_entries = types.ModuleType("homeassistant.config_entries")
        config_entries.ConfigEntry = type("ConfigEntry", (), {})
        exceptions = types.ModuleType("homeassistant.exceptions")
        exceptions.ConfigEntryAuthFailed = type(
            "ConfigEntryAuthFailed", (Exception,), {}
        )
        exceptions.ConfigEntryNotReady = type("ConfigEntryNotReady", (Exception,), {})
        core = types.ModuleType("homeassistant.core")
        core.HomeAssistant = type("HomeAssistant", (), {})
        ha = types.ModuleType("homeassistant")
        modules = {
            "aiohttp": types.SimpleNamespace(
                ClientError=type("ClientError", (Exception,), {})
            ),
            "homeassistant": ha,
            "homeassistant.helpers": hass_helpers,
            "homeassistant.helpers.typing": ha_typing,
            "homeassistant.helpers.dispatcher": dispatcher,
            "homeassistant.helpers.device_registry": dr_module,
            "homeassistant.helpers.entity_registry": er_module,
            "homeassistant.config_entries": config_entries,
            "homeassistant.exceptions": exceptions,
            "homeassistant.core": core,
        }
        saved = {name: sys.modules.get(name) for name in modules}
        sys.modules.update(modules)
        runtime_name = "custom_components.ferroli_connect.runtime"
        old_runtime = sys.modules.get(runtime_name)
        runtime_stub = types.ModuleType(runtime_name)
        runtime_stub.FerroliRuntime = type("FerroliRuntime", (), {})
        sys.modules[runtime_name] = runtime_stub
        try:
            sys.modules.pop("custom_components.ferroli_connect", None)
            integration = importlib.import_module("custom_components.ferroli_connect")
            entry = Entry()
            entry.entry_id = "current-entry"
            if children is not None:
                entry.data = {"device": {"child_devices": children}}
            integration._async_remove_legacy_thermostat(object(), entry)
            return registry.removed
        finally:
            sys.modules.pop("custom_components.ferroli_connect", None)
            if old_runtime is None:
                sys.modules.pop(runtime_name, None)
            else:
                sys.modules[runtime_name] = old_runtime
            for name, module in saved.items():
                if module is None:
                    sys.modules.pop(name, None)
                else:
                    sys.modules[name] = module

    assert invoke() == ["legacy"]
    assert invoke(owner=None) == ["legacy"]
    assert invoke(children=[]) == []
    assert invoke(children=[{"sdid": "child-sdid"}, {"sdid": "other"}]) == []
    assert invoke(children=[{"sdid": ""}]) == []
    device = Device()
    device.identifiers = {("ferroli_connect", "child-sdid"), ("other", "id")}
    assert invoke(device=device) == []
    device = Device()
    device.name = "Calefacción"
    assert invoke(device=device) == []
    assert invoke(owner="different-entry") == []
    assert invoke(entities=[types.SimpleNamespace(device_id="legacy")]) == []
    duplicate = Device()
    duplicate.id = "duplicate"
    assert invoke(extra_devices=[duplicate]) == []
