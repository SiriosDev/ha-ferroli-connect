"""Small async client for the API contract observed in Ferroli Connect 1.5.3."""

from __future__ import annotations

import asyncio
from urllib.parse import quote

import aiohttp

from .const import APP_SLUG, BASE_URL


class FerroliApi:
    def __init__(
        self, session: aiohttp.ClientSession, token: str | None = None
    ) -> None:
        self.session = session
        self.token: str | None = None
        self.token = token
        self.user: dict = {}
        self._refresh_lock = asyncio.Lock()

    async def request(
        self, method: str, path: str, *, params=None, data=None, auth=True
    ):
        for attempt in range(2):
            headers = {"APPSLUG": APP_SLUG}
            if auth and self.token:
                headers["Authorization"] = f"JWT {self.token}"
            timeout = aiohttp.ClientTimeout(total=20)
            async with self.session.request(
                method,
                BASE_URL + path,
                headers=headers,
                timeout=timeout,
                params=params,
                data=data,
            ) as response:
                if response.status in (401, 403) and auth and attempt == 0:
                    await self.refresh(expired_token=self.token)
                    continue
                if response.status in (401, 403):
                    raise PermissionError("Ferroli authentication failed")
                response.raise_for_status()
                return await response.json()
        raise PermissionError("Ferroli authentication failed")

    async def login(self, username: str, password: str):
        result = await self.request(
            "POST",
            "api/token",
            data={"username": username, "password": password},
            auth=False,
        )
        self.token = (
            result.get("token") or result.get("access") or result.get("access_token")
        )
        if not self.token:
            raise ValueError("Login response did not contain an access token")
        return await self.current_user()

    async def current_user(self):
        self.user = await self.request("GET", "api/current_user")
        return self.user

    async def devices(self):
        slug = self.user.get("slug")
        if not slug:
            raise ValueError("current_user response has no slug")
        all_rows = []
        seen_rows = set()
        page = 1
        while True:
            result = await self.request(
                "GET",
                f"api/users/{slug}/devices",
                params={"page_size": 100, "page": page, "app_slug": APP_SLUG},
            )
            if isinstance(result, list):
                rows = result
                count = len(rows)
                has_next = len(rows) == 100
            elif isinstance(result, dict):
                rows = result.get("results", [])
                if not isinstance(rows, list):
                    raise ValueError("Device response results is not a list")
                count = result.get("count")
                next_value = result.get("next")
                has_next = (
                    bool(next_value)
                    or len(rows) == 100
                    or (isinstance(count, int) and len(all_rows) + len(rows) < count)
                )
            else:
                raise ValueError("Device response is not a list or object")

            added = False
            for row in rows:
                if not isinstance(row, dict):
                    continue
                identity = str(row.get("slug") or row.get("device_code") or "")
                if identity and identity in seen_rows:
                    continue
                if identity:
                    seen_rows.add(identity)
                all_rows.append(row)
                added = True
            if not rows or not added or not has_next:
                break
            page += 1
            if page > 1000:
                raise ValueError("Device pagination exceeded 1000 pages")
        return {"results": all_rows, "count": len(all_rows)}

    async def gateway_info(self, user_slug: str, device_slug: str):
        if not user_slug or not device_slug:
            raise ValueError("Gateway user and device slugs are required")
        path = (
            f"api/users/{quote(str(user_slug), safe='')}/devices/"
            f"{quote(str(device_slug), safe='')}"
        )
        return await self.request("GET", path)

    async def mqtt_config(self):
        params = {"app_slug": APP_SLUG}
        token = await self.request("GET", "api/mqtt/token", params=params)
        config = await self.request("GET", "api/mqtt/app", params=params)
        return token, config

    async def boiler_info(self, wifi_box_slug: str):
        if not wifi_box_slug:
            raise ValueError("Boiler gateway slug is required")
        path = (
            "apps/topiot_ferroli_temperature_controller/boiler_info/"
            f"{quote(str(wifi_box_slug), safe='')}"
        )
        return await self.request("GET", path)

    async def boiler_points(self, wifi_box_slug: str):
        if not wifi_box_slug:
            raise ValueError("Boiler gateway slug is required")
        path = (
            "apps/topiot_ferroli_temperature_controller/boiler_points/"
            f"{quote(str(wifi_box_slug), safe='')}"
        )
        return await self.request("GET", path)

    async def thermostat_points(self, wifi_box_code: str, sdid: str):
        """Read thermostat room-current and target points; never sends controls."""
        if not wifi_box_code or not sdid:
            raise ValueError("Thermostat identifiers are required")
        path = (
            "apps/topiot_ferroli_temperature_controller/thermostat_points/"
            f"{quote(str(wifi_box_code), safe='')}/{quote(str(sdid), safe='')}"
        )
        return await self.request("GET", path)

    async def refresh(self, expired_token: str | None = None):
        async with self._refresh_lock:
            if expired_token is not None and expired_token != self.token:
                return self.token
            if not self.token:
                raise PermissionError("Ferroli authentication failed")
            try:
                result = await self.request(
                    "POST",
                    "api/token/refashion",
                    data={"token": self.token},
                    auth=False,
                )
            except aiohttp.ClientResponseError as err:
                if err.status == 400:
                    raise PermissionError("Ferroli token refresh was rejected") from err
                raise
            refreshed = (
                result.get("token")
                or result.get("access")
                or result.get("access_token")
            )
            if not refreshed:
                raise ValueError("Token refresh response has no token")
            self.token = refreshed
            return refreshed
