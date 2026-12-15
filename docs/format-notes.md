# Format notes: Toshiba VIDAA / October 2026

Source: terminal analysis supplied by the project owner, dated 25 October 2026. No original databases accompany this repository. All findings below are reported observations, not a complete reverse engineering of VIDAA.

| Field | Original | Edited old | New export |
|---|---:|---:|---:|
| SQLite user_version | 43 | 43 | 43 |
| SQLite schema_version | 19 | 19 | 47 |
| Page size | 1024 | 1024 | 1024 |
| Service / DigitalService / Lcn / ServiceItem rows | 651 | 651 | 630 |
| ServiceList rows | 6 | 6 | 7 |
| Tuner rows | 59 | 59 | 60 |
| Version.Version | not reported | 24 | 27 |
| integrity_check | ok | ok | ok |

New export: list 6 `Astra 19,2°`, 565 TV entries (`MediaType=1`), 65 radio entries (`MediaType=2`). TV numbering 1–1791, radio 100–214. The same program number can therefore occur in different media groups. List 7 `Recommend` exists but contains no ServiceItem entries. AnalogService and TerrFrequencylist empty in all three snapshots.

Relations observed from schema and queries:

- `ServiceItem.ServiceId` → `Service.Pid`; `ServiceItem.ServiceListId` → `ServiceList.Pid`.
- `DigitalService.ServiceId` → `Service.Pid`; `DigitalService.TunerId` → `Tuner.TunerId`.
- `Lcn` associates a service/list with a logical channel number. Example: Das Erste HD has displayed channel 1 and LCN 100; similar-named entries exist at channels 100 and 1000. Do not assume LCN equals the user-defined program number or same-name entries have the same tuning identity.
- `ServiceItem.ChannelNumber` is the field used in the demonstrated restoration. The exact semantics of vendor-specific fields such as `ServiceItem1`–`ServiceItem11` are unknown. They must not be modified without evidence.

A previous script created `servicelist_repariert.db` with all 89 desired TV positions 1–89, all flagged unencrypted, and SQLite integrity_check `ok`. No successful USB import or restart persistence was recorded: copying to `/media/.../INTENSO` failed because the mount was absent. The original 89-entry order is reproduced in `examples/astra-89-2026-10.csv`, without device identifiers. 84 entries had multiple name candidates; 2 were reported as UUID matches and 3 as single name matches. The new editor requires explicit selection if identity is ambiguous. The example CSV lacks UUID and DVB identity because those values were not provided.

Next validation: retain the original export privately; check exact TV model and firmware; compare DB differences before/after edit; test USB import on the TV; test channel tuning, restart and repeat export. If sorting resets, inspect operator/LCN/automatic channel update settings where available. Do not claim a firmware fix or universal VIDAA compatibility.
