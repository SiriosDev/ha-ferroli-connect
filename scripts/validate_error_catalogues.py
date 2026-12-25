import json
import re
import sys
from pathlib import Path

ERROR_CODES_DIR = (
    Path(__file__).resolve().parent.parent
    / "custom_components"
    / "ferroli_connect"
    / "error_codes"
)
LANGUAGE_CODE = re.compile(r"[a-z]{2}\Z")
DEFINITION_FIELDS = (
    "code",
    "anomaly",
    "cause",
    "solution",
    "extra",
    "description",
)


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _require_text(value, message):
    _require(isinstance(value, str) and value.strip(), message)


def _catalogue_name(path):
    return " ".join(part.capitalize() for part in path.stem.split("_"))


def _validate_catalogue(path):
    try:
        catalogue = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as err:
        raise ValueError(f"invalid JSON: {err}") from err
    except (OSError, UnicodeError) as err:
        raise ValueError(f"cannot read file: {err}") from err

    _require(isinstance(catalogue, dict) and catalogue, "expected catalogue object")
    _require_text(catalogue.get("name"), "missing or invalid catalogue name")
    _require(
        catalogue["name"] == _catalogue_name(path),
        f"catalogue name must be {_catalogue_name(path)!r}",
    )
    languages = [language for language in catalogue if language != "name"]
    _require(languages, "expected at least one language catalogue")

    for language, data in catalogue.items():
        if language == "name":
            continue
        _require(
            isinstance(language, str) and LANGUAGE_CODE.fullmatch(language),
            f"invalid language code {language!r}; expected two lowercase letters",
        )
        _require(isinstance(data, dict), f"{language}: expected an object")

        for field in ("definitions", "extras", "codes"):
            _require(field in data, f"{language}: missing {field!r}")

        definitions = data["definitions"]
        _require(
            isinstance(definitions, dict),
            f"{language}: 'definitions' must be an object",
        )
        for field in DEFINITION_FIELDS:
            _require(field in definitions, f"{language}: missing definition {field!r}")
            _require_text(
                definitions[field],
                f"{language}: definition {field!r} must be a non-empty string",
            )

        extras = data["extras"]
        _require(isinstance(extras, list), f"{language}: 'extras' must be an array")
        for index, extra in enumerate(extras):
            _require_text(
                extra,
                f"{language}: extras[{index}] must be a non-empty string",
            )

        codes = data["codes"]
        _require(
            isinstance(codes, dict) and codes,
            f"{language}: 'codes' must be a non-empty object",
        )
        for code, details in codes.items():
            _require_text(code, f"{language}: code keys must be non-empty strings")
            _require(
                isinstance(details, dict),
                f"{language}/{code}: expected an object",
            )
            _require("anomaly" in details, f"{language}/{code}: missing 'anomaly'")
            _require_text(
                details["anomaly"],
                f"{language}/{code}: 'anomaly' must be a non-empty string",
            )
            _require(
                isinstance(details.get("causes"), list) and details["causes"],
                f"{language}/{code}: 'causes' must be a non-empty array",
            )

            for index, cause in enumerate(details["causes"]):
                prefix = f"{language}/{code}/causes[{index}]"
                _require(isinstance(cause, dict), f"{prefix}: expected an object")
                _require("cause" in cause, f"{prefix}: missing 'cause'")
                _require_text(
                    cause["cause"],
                    f"{prefix}: 'cause' must be a non-empty string",
                )
                solutions = cause.get("solutions")
                _require(
                    isinstance(solutions, list),
                    f"{prefix}: 'solutions' must be an array",
                )
                for solution_index, solution in enumerate(solutions):
                    _require_text(
                        solution,
                        f"{prefix}/solutions[{solution_index}] must be a non-empty string",
                    )


def main():
    paths = sorted(ERROR_CODES_DIR.glob("*/*.json"))
    if not paths:
        print(f"No JSON catalogues found in {ERROR_CODES_DIR}", file=sys.stderr)
        return 1

    failures = 0
    for path in paths:
        try:
            _validate_catalogue(path)
        except ValueError as err:
            failures += 1
            print(f"{path.name}: {err}", file=sys.stderr)

    if failures:
        print(f"Found {failures} invalid catalogue(s).", file=sys.stderr)
        return 1

    print(f"Validated {len(paths)} error catalogue(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
