"""Repairs for Ferroli boiler errors."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.components.repairs import RepairsFlow, RepairsFlowResult
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers import selector

from .const import (
    CONF_ERROR_CODE_MODEL,
    DOMAIN,
    ERROR_CODE_MODEL_NONE,
    ERROR_CODE_MODELS,
)

GENERIC_ERROR_DETAILS = {
    "en": "No description is available for this error code and selected boiler model.",
    "es": "No hay una descripción disponible para este código de error y el modelo de caldera seleccionado.",
    "it": "Non è disponibile una descrizione per questo codice errore e per il modello di caldaia selezionato.",
    "fr": "Aucune description n’est disponible pour ce code d’erreur et le modèle de chaudière sélectionné.",
    "el": "Δεν υπάρχει διαθέσιμη περιγραφή για αυτόν τον κωδικό σφάλματος και το επιλεγμένο μοντέλο λέβητα.",
    "pl": "Brak opisu tego kodu błędu dla wybranego modelu kotła.",
    "ro": "Nu este disponibilă o descriere pentru acest cod de eroare și modelul de centrală selectat.",
}


def _format_error_details(attributes, language):
    """Format catalogue details, or return a localized generic description."""
    if attributes is None:
        locale = (language or "en").split("-", maxsplit=1)[0].lower()
        locale = {"ell": "el", "pol": "pl"}.get(locale, locale)
        return GENERIC_ERROR_DETAILS.get(locale, GENERIC_ERROR_DETAILS["en"])

    details = [attributes["anomaly"]]
    for cause in attributes["causes"]:
        cause_label, solution_label = cause
        solutions = "; ".join(cause[solution_label])
        details.append(
            f"- **{cause_label}:** {cause[cause_label]} "
            f"**{solution_label}:** {solutions}"
        )
    if attributes["extras"]:
        details.extend(f"- {extra}" for extra in attributes["extras"])
    return "\n\n".join(details)


def update_boiler_error_repair(
    hass, entry, error_code, attributes, language, has_model_catalogue
):
    """Create or remove the repair issue as the reported boiler error changes."""
    issue_id = f"boiler_error_{entry.entry_id}"
    if error_code is None or error_code == "0":
        ir.async_delete_issue(hass, DOMAIN, issue_id)
        return

    error_details = _format_error_details(attributes, language)
    ir.async_create_issue(
        hass,
        DOMAIN,
        issue_id,
        config_entry_id=entry.entry_id,
        is_fixable=True,
        severity=ir.IssueSeverity.ERROR,
        translation_key="boiler_error",
        translation_placeholders={
            "error_code": error_code,
            "error_details": error_details,
        },
        data={
            "entry_id": entry.entry_id,
            "has_model_catalogue": has_model_catalogue,
            "error_code": error_code,
            "error_details": error_details,
        },
    )


class BoilerErrorRepairFlow(RepairsFlow):
    """Let users select a catalogue or confirm a manually resolved fault."""

    async def async_step_init(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        if not self.data["has_model_catalogue"]:
            return await self.async_step_select_model()
        return await self.async_step_confirm()

    async def async_step_select_model(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        if user_input is not None:
            entry = self.hass.config_entries.async_get_entry(self.data["entry_id"])
            if entry is None:
                return self.async_abort(reason="entry_not_found")
            model = user_input[CONF_ERROR_CODE_MODEL]
            self.hass.config_entries.async_update_entry(
                entry,
                options={
                    **entry.options,
                    CONF_ERROR_CODE_MODEL: model,
                },
            )
            from .sensor import _boiler_error_attributes, _load_error_code_catalogue

            error_codes = await self.hass.async_add_executor_job(
                _load_error_code_catalogue, model
            )
            attributes = _boiler_error_attributes(
                self.data["error_code"],
                self.hass.config.language,
                error_codes,
            )
            self.data["has_model_catalogue"] = True
            self.data["error_details"] = _format_error_details(
                attributes, self.hass.config.language
            )
            update_boiler_error_repair(
                self.hass,
                entry,
                self.data["error_code"],
                attributes,
                self.hass.config.language,
                True,
            )
            return await self.async_step_confirm()

        return self.async_show_form(
            step_id="select_model",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ERROR_CODE_MODEL): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[
                                model
                                for model in ERROR_CODE_MODELS
                                if model != ERROR_CODE_MODEL_NONE
                            ],
                            mode=selector.SelectSelectorMode.DROPDOWN,
                            translation_key=CONF_ERROR_CODE_MODEL,
                        )
                    )
                }
            ),
            description_placeholders={
                "error_code": self.data["error_code"],
                "error_details": self.data["error_details"],
            },
        )

    async def async_step_confirm(
        self, user_input: dict[str, bool] | None = None
    ) -> RepairsFlowResult:
        if user_input is not None:
            if user_input["confirm"]:
                return self.async_create_entry(data={})
            return self.async_abort(reason="not_confirmed")

        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({vol.Required("confirm"): bool}),
            description_placeholders={
                "error_code": self.data["error_code"],
                "error_details": self.data["error_details"],
            },
        )


async def async_create_fix_flow(hass, issue_id, data):
    """Create the flow used to resolve a boiler error repair."""
    return BoilerErrorRepairFlow()
