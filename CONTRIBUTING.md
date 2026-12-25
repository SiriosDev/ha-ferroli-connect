# Contributing

Thanks for helping improve Ferroli Connect. Before opening an issue or pull
request, search the existing discussions and keep reports focused on one
problem or change.

## Issues

Choose the closest GitHub issue form:

- **General issue** for questions or reports that do not fit another form.
- **Feature request** to suggest a new capability or improvement.
- **Troubleshooting** for help diagnosing a problem. Include the exact device
  model and software versions, reproduction steps, and only relevant,
  redacted logs.
- **Device compatibility report** to document tested support for a specific
  model and its features. Search first: a new report for a model that already
  has an open compatibility issue will be closed as a duplicate. Add new
  firmware results and feature findings to that existing issue so evidence
  stays together.

Never post passwords, access tokens, account details, unredacted logs, or
personal information. Compatibility reports document observed results; they
do not guarantee behaviour across all firmware versions or installations.

## Pull requests

Use the general pull request template for code, documentation, and other
changes. Use the error-catalogue template when adding a boiler error-code
catalogue. Both templates include a checklist confirming that you have read
this guide.

Keep changes focused, follow the existing code and documentation conventions,
and update directly related documentation. Run the relevant offline checks
before submitting. From the repository root, the full documented test set is:

```powershell
python -m compileall -q custom_components tests
python tests/test_ferroli_codec.py
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "."
uv tool run pytest tests/test_ferroli_connect.py
node --test tests/test_ferroli_weekly_schedule_ui.cjs
```

Run pytest through `uv tool run`; do not install pytest into the base Python
environment. Tests must not require Ferroli credentials or live cloud/MQTT
access. If a check cannot be run, explain why in the pull request.

Do not claim protocol behaviour that has not been verified. In particular,
publishing a command is not proof that the device saved or applied it. Keep
credentials and personal data out of source, tests, fixtures, and logs.

## Local Git hooks

To prevent pushing a release tag that does not match the integration version,
enable the repository's pre-push hook once in each clone:

```powershell
git config core.hooksPath .githooks
```

The hook requires pushed tag names to match `v` followed by the `version` in
`custom_components/ferroli_connect/manifest.json`. If a tag does not match,
the push is rejected and that local tag is deleted.

## Adding an error-code catalogue

1. Confirm the exact boiler model and locate a reliable source, preferably the
   official manual for that model. Record the source title and relevant
   edition/page in the pull request; include or link source material when
   permitted.
2. Add a JSON file to a manufacturer subfolder under
   `custom_components/ferroli_connect/error_codes/`, using a lowercase
   underscore-separated filename matching the model key.
3. Use an existing JSON catalogue as the schema reference. Add a root-level
   `name` field outside the language entries, using the filename in Title
   Case. Preserve the localized `definitions`, `extras`, and `codes` sections.
   Each code entry should follow the same `anomaly` and `causes` structure as
   the example. Keep the same set of code keys across locales, and provide
   accurate localized text for each locale included.
4. The selector derives the manufacturer from the subfolder and the boiler
   name from the root-level `name` field; no separate model registration is
   needed.
5. Check the source against every code and description. Do not infer causes,
   repairs, or undocumented device behaviour, and do not present descriptions
   as a diagnosis. Error information is guidance only; users should consult
   the official manual or a qualified technician.
6. Run the relevant tests, including
   `uv tool run pytest tests/test_ferroli_connect.py`, and summarize the source
   and validation in the error-catalogue pull request template.

The existing catalogues in `custom_components/ferroli_connect/error_codes/`
are the authoritative examples for structure and formatting.
