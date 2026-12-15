<div align="center">

# VIDAA Channel Editor

**Edit, restore and back up your TV channel list in your browser.**

Linux · Windows · macOS

[![Latest release](https://img.shields.io/github/v/release/petrk94/VIDAA-Channel-Editor?include_prereleases&label=release)](https://github.com/petrk94/VIDAA-Channel-Editor/releases)
[![GitHub stars](https://img.shields.io/github/stars/petrk94/VIDAA-Channel-Editor?style=flat)](https://github.com/petrk94/VIDAA-Channel-Editor/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/petrk94/VIDAA-Channel-Editor?style=flat)](https://github.com/petrk94/VIDAA-Channel-Editor/forks)
[![License](https://img.shields.io/github/license/petrk94/VIDAA-Channel-Editor)](LICENSE)
[![Open issues](https://img.shields.io/github/issues/petrk94/VIDAA-Channel-Editor)](https://github.com/petrk94/VIDAA-Channel-Editor/issues)

**[Download v0.4.1](https://github.com/petrk94/VIDAA-Channel-Editor/releases/tag/v0.4.1)** · [All releases](https://github.com/petrk94/VIDAA-Channel-Editor/releases) · [Anleitung auf Deutsch](START-HIER.md)

</div>

---

## Why I built this

My mother has a Toshiba TV running VIDAA OS. I spent time arranging the channels, only to find that the TV did not reliably keep the new order.

I looked at existing channel editors, but the ones I found were either outdated, limited to Windows or did not meet my needs for this particular VIDAA export.

With ChatGPT's help, I used SQLite and a series of terminal commands to examine the exported channel database. I compared three database files, worked out how the channels were organised and managed to reconstruct my preferred order of 89 channels in a new database.

Rather than leave that work in a terminal window, I decided to turn it into a free application and share what I learned. I built this editor with AI assistance from ChatGPT, hoping it might save somebody else the same trouble.

I also wanted a tool that people with little computer experience could use. You should not have to understand SQLite, Python or the command line just to put your favourite TV channels in order.

## What you can do

| | Feature |
| :--- | :--- |
| **Edit** | Reorder TV and radio channels by dragging them, moving them up or down, or entering a position. |
| **Review** | See the old and new channel numbers before exporting your changes. |
| **Restore** | Save your preferred order as a CSV profile and reuse it after a new channel scan. |
| **Back up** | Keep automatic local copies of opened databases and generated TV files, with a history of versions. |
| **Export** | Download a new TV database or a separate SQL dump for analysis. |
| **Choose a language** | Use the editor in English or German, with more languages welcome. |

The editor runs locally in your browser. Your channel list is not uploaded to a website.

## Getting started

### 1. Download and start the editor

Download the current [v0.4.1 source package from Releases](https://github.com/petrk94/VIDAA-Channel-Editor/releases/tag/v0.4.1) and extract the entire ZIP into a folder on your computer.

| Operating system | Start file |
| :--- | :--- |
| Windows | `Start-Windows.bat` — double-click |
| Linux | `Start-Linux.sh` — run as a program |
| macOS | `Start-macOS.command` — open from Finder |

The starter prepares the application and opens your browser. You do not need to install Python yourself or set up a server. If a suitable Python runtime is missing, the starter downloads one into the application folder. This may require internet access on the first start; subsequent starts can work offline. No administrator rights or system-wide installation are intended.

If the start file does not open, see the [English quick start](START-HERE.md) or [German quick start](START-HIER.md). Self-contained portable builds are planned; the current source package uses the starter scripts.

### 2. Get your TV channel list

1. Find a USB stick (a small portable storage device). Back up anything already on it.
2. Insert it into a USB port on the side or back of your TV.
3. Open the TV settings with your remote control and look for the channel-list export option.
4. Save the list to the USB stick, then connect it to your computer.
5. Open the exported `servicelist.db` file in the editor.

Some televisions require a FAT32-formatted USB stick. FAT32 is a way of storing files on the stick. Formatting erases its contents, so do not format a stick without backing it up first. Menu names and export formats differ by model.

### 3. Arrange, check and save

Change your channel order, review the before-and-after table and download the new database. The editor keeps the original file untouched and stores local backup copies.

Copy the new database to the original export location on the USB stick, using the filename expected by your TV. Import it through the TV's normal channel-list menu. Check that the channels still work and that the order survives a restart.

Keep a separate copy of the original USB export in case you need to restore it.

[Detailed German guide](docs/guide-de.md) · [Backup and recovery](docs/backups.md)

---

## Supported devices

The project currently focuses on the SQLite channel-list format found in my Toshiba VIDAA TV (Astra 19.2°E, SQLite `user_version=43`).

| Device / format | Read and analyse | Edit / SQLite integrity | Import on TV | Order after restart |
| :--- | :---: | :---: | :---: | :---: |
| Toshiba / VIDAA, original test export | Passed | Passed | Not yet verified | Not yet verified |
| Other VIDAA devices | Awaiting reports | — | — | — |
| Other manufacturers / formats | Awaiting reports | — | — | — |

The exact Toshiba model and firmware still need to be recorded. A successful SQLite integrity check does not guarantee that a TV will accept an edited file. The editor does not change tuning data or decrypt subscription channels.

[Device compatibility registry](compatibility/README.md) · [Technical format notes](docs/format-notes.md)

## Translations

<!-- translations:start -->
| Language | UI strings | Coverage |
| :--- | ---: | :--- |
| English (`en`) | 147 / 147 | `██████████` 100% |
| Deutsch (`de`) | 147 / 147 | `██████████` 100% |
<!-- translations:end -->

Coverage counts non-empty UI strings against the English reference. It does not measure translation quality, and technical backend messages are still in English.

Want to add your language or improve an existing translation? The strings are kept in simple JSON files. See the [translation guide](docs/translations.md).

## Feedback and other TV models

I would be happy to hear whether the editor works for you. If you run into a problem, have an idea or want to test another TV, please [open an issue](https://github.com/petrk94/VIDAA-Channel-Editor/issues/new/choose).

If you report a device, include the manufacturer, model, firmware and what you actually tested: opening the export, editing it, importing it on the TV, checking reception or restarting the TV.

There is also a read-only compatibility probe for unknown SQLite exports. It creates a report of the database structure without including channel records or keys. Please review the report before sharing it, and do not upload your original database, SQL dumps or local backups.

[How to contribute and test](CONTRIBUTING.md) · [Report a bug or device](https://github.com/petrk94/VIDAA-Channel-Editor/issues/new/choose)

## For developers

`app.py` serves the local browser interface, `editor.py` handles SQLite editing, and `web/locales/` contains the translations.

```sh
python3 app.py
python3 -m unittest discover -s tests -v
```

The CSV profile stores an order and optional matching identifiers for one selected TV or radio group. It is not a tuning database. Apply it to a fresh TV export, review ambiguous or missing matches, then export the database. The SQL dump is for analysis or backup, not direct TV import.

All application data is processed locally. Automatic original and export backups are stored in `backups/`. Save that folder before replacing or deleting the application directory. GitHub badges above are hosted externally; they are not part of the offline application.

---

Released under the [MIT License](LICENSE). This is an independent project and is not affiliated with VIDAA, Toshiba or Hisense.
