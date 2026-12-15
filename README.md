# VIDAA Channel Editor

**Linux-first, offline TV channel-list editing.** A small independent open-source project, not affiliated with VIDAA, Toshiba or Hisense. Also designed for Windows and macOS.

**v0.2.0 — experimental.** The supported SQLite layout (`user_version=43`) comes from a Toshiba VIDAA Astra 19.2°E export. The exact model and firmware are not yet recorded; the real TV import and persistence tests are still outstanding. No claims are made for other manufacturers or formats. Help us expand the [compatibility registry](compatibility/README.md).

## Quick start

Python 3.10+ and a modern browser; no Tkinter, pip, Node.js, internet connection or build step required.

```sh
python3 app.py
```

On Windows use `py app.py` if `python3` is unavailable. On Linux install Python if necessary (`sudo apt install python3` on Ubuntu/Zorin). The program opens your default browser at a random loopback port. If it does not open, copy the printed URL. Stop the program with Ctrl+C in the terminal. Do not expose the local server over a network; it is a single-user local application. Browser file dialogs and download locations follow the browser/OS settings.

## Workflow

| Step | Action |
| --- | --- |
| 1. Export | On the TV, look in Settings → Channel/Broadcast for the USB channel-list export. Exact menu labels, USB format and folder structure depend on model. |
| 2. Backup | Copy the original USB export to a safe location. Find `servicelist.db`; do not edit the only copy. |
| 3. Open | Start the editor and choose/drop the SQLite file. Unsupported layouts are rejected. |
| 4. Sort | Select a TV or radio group. Search, filter, move up/down, enter a rank, or drag a row. Undo and reset are available. Existing number slots are preserved unless compact numbering is selected. |
| 5. Profile | Save a CSV for future rescans. Import a saved CSV into a **fresh** TV export, review matches and choose ambiguous entries manually. |
| 6. Export | Download a new `servicelist.db` (all edited groups included). SQL export is a separate analysis/backup format, not a TV import file. |
| 7. Test | Copy the new DB to the original export path on USB, using the TV's expected filename. Import through the normal TV menu, check reception, restart and verify persistence. Restore the backup if anything fails. |

The UI is available in English and German. See [German guide](docs/guide-de.md) and [format notes](docs/format-notes.md).

### CSV profiles

A CSV saves ordering and matching identifiers for **one selected group**. It is not a tuning database. Columns: `position,name,uuid,encrypted,hd,oid,tid,sid`. The first two columns are required. The importer uses exact case-insensitive names, optional HD/encryption constraints, then UUID/DVB identifiers to narrow matches. Missing/ambiguous entries are shown; nothing is silently selected when multiple candidates remain. Review before applying. The matched channels go to the front, the rest keep relative order, and the group is numbered consecutively from 1. The example profile is the 89-channel Astra order from the original project, not a current guaranteed reception list.

### Privacy and safety

All processing is on the computer; no CDN, telemetry, or remote upload. The original file is not modified. The server uses a temporary copy; close the terminal after use. SQL dumps and CSV profiles can include technical identifiers; do not publish them without review. Only share the schema-only compatibility report, not the original DB. The editor does not change encrypted/free flags or tuning data, and cannot decrypt paid channels. SQLite checks cannot prove that a television accepts the file or preserves its order.

## Community and new devices

Users of any TV brand are welcome to experiment **with backups** and submit their findings. See [CONTRIBUTING.md](CONTRIBUTING.md), [device compatibility](compatibility/README.md), and the issue templates. The read-only probe can analyze SQLite schemas even when the editor cannot open them. Device model and firmware are entered manually, because the export does not reliably identify hardware. A matching layout is not proof of successful TV import.

## Development

```sh
python3 -m unittest discover -s tests -v
```

`app.py` serves the local HTTP application, `editor.py` contains the SQLite engine, `web/` contains the UI and locale files, and `compatibility_probe.py` is the standalone diagnostic. See [translation guide](docs/translations.md). MIT license.
