# VIDAA Channel Editor

A small offline, cross-platform desktop editor for USB-exported VIDAA SQLite channel lists. Independent community project; not affiliated with VIDAA, Toshiba or Hisense.

**v0.1.0 — experimental.** Target layout: `servicelist.db`, SQLite `user_version=43`, `ServiceItem`, `Service`, `DigitalService`, `Tuner`, `Lcn`, `ServiceList` and `Version`. Based on a Toshiba Astra 19.2°E export analysed in October 2026. Real TV import has not been verified for this implementation. Do not use with a live TV database, other formats or without a backup.

## Run

Python 3.10+ with Tkinter; no pip dependencies.

- Windows/macOS: install Python from python.org (including Tcl/Tk), extract this project and run `python app.py` (or `python3 app.py`).
- Ubuntu/Zorin: install Python 3.10+ and the matching Tkinter package, then `python3 app.py`. For a system Python older than 3.10, use a newer Python with Tk support. Ubuntu/Zorin: `sudo apt install python3 python3-tk`.

## Workflow

1. Export the channel list using your TV's USB export menu. Keep a separate untouched backup.
2. Open the exported database. Select the TV or radio group, search, move channels up/down or to a rank. The default preserves existing numeric slots; choose **Number from 1** for compact numbering.
3. Save to a **new** database. The editor never overwrites an existing file. Only one list/media group is edited per save; to edit another group, reopen the newly saved file.
4. Export your desired order as a CSV profile. After a new scan, open the fresh TV export, restore the CSV, review ambiguous and missing entries, then save another copy. Restore places matched channels first and compacts the entire selected group; remaining channels keep their relative order. Profile matching requires exact names (case-insensitive) and respects recorded HD/encryption flags; renamed stations may require manual moves.
5. Copy the new database to USB under the exact filename expected by your TV (typically `servicelist.db`). Import via the TV's normal menu. Verify channels actually tune, then restart and re-export to check persistence. If import fails, stop and restore the original via normal TV controls. Settings menus vary by model.
6. Optionally export a SQL text dump of the last saved database. SQL is for analysis/backup, not direct USB import. It may include private identifiers or keys; do not post it publicly.

## Safety and limitations

- Source SHA-256 checked before saving; unknown schema versions, active SQLite sidecars and ServiceItem triggers rejected.
- Only `ServiceItem.ChannelNumber` is changed on a copy, in a transaction. `Lcn` (broadcaster/operator logical channel numbers), tuning data, UUIDs, encryption flags and other groups are preserved. SQLite integrity and foreign-key checks run before publication of the copy.
- Multiple same-name services are normal. The profile matcher prefers a unique compatible UUID or DVB tuple (ONID/TSID/SID); remaining ambiguity requires explicit choice. No inference about whether a station is actually on air.
- The tool does not fix firmware, disable automatic updates, decrypt TV channels or promise persistence. Different hardware, database versions, operators and imports need validation.
- Example profile: 89 desired free-to-air Astra TV entries, derived from the documented October export; review duplicates and any missing/renamed stations. It is not a current satellite directory.
- Do not commit real TV exports or full SQL dumps: columns may contain device-specific UUIDs, authorization data or BISS keys. Synthetic fixtures only.

## Development

`python -m unittest discover -s tests -v`

The tests use synthetic databases, not actual television exports. CI is configured for Linux, Windows and macOS; CI results will only exist after pushing to GitHub. GUI and physical TV tests remain open.

## References

- [ChanSort](https://github.com/PredatH0r/ChanSort), an established alternative supporting several VIDAA formats.
- [Hisense VIDAA U7.6 manual](https://hisense.de/wp-content/uploads/2024/02/90075_MT9618_U76_VIDAA_pdf_large_ger_20240315.pdf), troubleshooting chapter, printed page 89 (lost channel ordering).

## License

MIT. See LICENSE.
