"""Frontend assets for the weekly schedule card and panel."""
from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import DOMAIN

STATIC_URL = f"/{DOMAIN}_static"
PANEL_URL_PATH = "ferroli-weekly-program"
FRONTEND_MODULE_URL = f"{STATIC_URL}/weekly_schedule_ui.js?v=24"
_STATIC_PATHS_REGISTERED = f"{DOMAIN}_static_paths_registered"
_PANEL_REGISTERED = f"{DOMAIN}_weekly_panel_registered"
_PANEL_TITLES = {
    "en": "Schedule",
    "es": "Prog.",
    "it": "Prog.",
    "el": "Πρόγρ.",
    "pl": "Prog.",
    "ro": "Prog.",
}


def _localized_panel_title(language: str | None) -> str:
    """Return the panel title in Home Assistant's configured language."""
    locale = (language or "en").split("-", maxsplit=1)[0].lower()
    locale = {"ell": "el", "pol": "pl"}.get(locale, locale)
    title = _PANEL_TITLES.get(locale, _PANEL_TITLES["en"])
    return f"Connect {title}"


async def async_register_frontend(hass: HomeAssistant) -> None:
    """Serve the dashboard module and register the schedule panel."""
    if not hass.data.get(_STATIC_PATHS_REGISTERED):
        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(
                    STATIC_URL,
                    str(Path(__file__).parent / "www"),
                    cache_headers=False,
                )
            ]
        )
        hass.data[_STATIC_PATHS_REGISTERED] = True

    frontend.add_extra_js_url(hass, FRONTEND_MODULE_URL)
    if not hass.data.get(_PANEL_REGISTERED):
        await panel_custom.async_register_panel(
            hass=hass,
            frontend_url_path=PANEL_URL_PATH,
            webcomponent_name="ferroli-weekly-program-panel",
            sidebar_title=_localized_panel_title(hass.config.language),
            sidebar_icon="mdi:calendar-clock",
            module_url=FRONTEND_MODULE_URL,
            handle_safe_area=True,
        )
        hass.data[_PANEL_REGISTERED] = True


def async_remove_frontend(hass: HomeAssistant) -> None:
    """Remove the dashboard module and panel when schedule sending is disabled."""
    frontend.remove_extra_js_url(hass, FRONTEND_MODULE_URL)
    if hass.data.get(_PANEL_REGISTERED):
        frontend.async_remove_panel(
            hass, PANEL_URL_PATH, warn_if_unknown=False
        )
        hass.data[_PANEL_REGISTERED] = False
