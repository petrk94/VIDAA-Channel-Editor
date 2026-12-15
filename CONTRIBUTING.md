# Contributing / Mitmachen

Everyone is welcome to test, translate, report problems or contribute support for other TV models. We are Linux-first and welcome Windows/macOS testing too. Do not assume that all VIDAA TVs or all SQLite channel lists are compatible.

## Test an unknown export without editing it

```sh
python3 compatibility_probe.py /path/to/servicelist.db \
  --manufacturer Toshiba --model 'MODEL FROM LABEL' \
  --firmware 'VERSION FROM SETTINGS' --output compatibility-report.json
```

The probe opens SQLite read-only. It reports schema and column metadata, SQLite versions, integrity status and (for recognized formats) group sizes. It does **not** include channel rows, UUID values, keys, serial numbers or full SQL dumps. It cannot determine the hardware model reliably, test television import or certify compatibility. Review the report before attaching it; unusual schema identifiers or user-entered device fields might still reveal information. Do not upload original databases, SQL dumps, keys or serial numbers.

## Test a recognized layout

1. Keep an untouched TV export. Open a copy in the editor. Record whether parsing succeeds.
2. Change two or three unencrypted channels; export a new DB. Record editor version, OS, output and any errors. Do not use undocumented service menus.
3. Import through the normal TV USB menu. Check reception, restart, and verify persistence. Optionally re-export and compare the order. If rejected, restore the original.
4. Open a **Device compatibility** issue with the report and independent results for read, write, TV import, tune and restart persistence. For crashes or UI problems use **Bug report**. Do not mark unperformed tests as passed.

Maintainers will review the issue and update `compatibility/devices.json` with the reported status, exact model/firmware if known, and issue reference. A report alone does not mean supported hardware. For another format, add a separate adapter and synthetic fixture; do not loosen schema checks simply to make it open.

## Translations

See [docs/translations.md](docs/translations.md). Native-language reviewers are very welcome.
