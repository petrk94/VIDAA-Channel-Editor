# Translations

All user-interface translations are stored under `web/locales/` (UTF-8 JSON). English is the fallback. German is included.

1. Copy `en.json` to a language code such as `fr.json` or `ja.json`.
2. Translate values, never keys. Preserve placeholders like `{name}`, `{n}`, `{total}`. Keep language natural and describe actions clearly.
3. Add an entry such as `{"code":"fr","name":"Français"}` to `index.json`. The app lists registered languages automatically and remembers the selected language locally.
4. Run `python3 scripts/translation_status.py` to refresh the README coverage table. Run the tests and open the app to check labels, dialogs, overflow, and language switching. Submit a pull request.

Backend diagnostics are currently English; contributions to structured localized error codes and documentation are welcome. Do not translate channel names or technical identifiers.
