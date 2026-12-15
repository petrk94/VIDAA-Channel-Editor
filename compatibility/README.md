# Device compatibility registry

This is a community-maintained registry, not a manufacturer certification. `devices.json` tracks **separate** evidence for schema read, edited SQLite integrity, TV USB import, reception and persistence. Each field is `passed`, `failed`, `not_tested` or `unknown`; a successful SQLite write does not imply a successful TV import.

| Manufacturer / platform | Model | Read | Edited DB | TV import | Restart |
| --- | --- | --- | --- | --- | --- |
| Toshiba / VIDAA | Exact model unknown | Original analysis passed | Original 89-channel repair passed | Not tested | Not tested |

The historical result is from October 25, 2026; it is not a hardware verification of v0.2.0. New entries must cite a public issue or other documented test evidence. For other brands, use the read-only diagnostic first. Unknown formats are not supported for editing until a dedicated implementation and fixtures exist.
