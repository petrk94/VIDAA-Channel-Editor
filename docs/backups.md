# Local backups and revision safety (v0.4.0)

- A successfully validated database is saved byte-for-byte before editing. A failed backup prevents opening it for editing. The USB export is never written by the application.
- `backups/objects/<SHA-256>.db` stores one copy per distinct byte sequence. Separate JSON history entries record imports, exports, reopen events, dates, names and internal data versions. Export records identify their source hash. Same-content exports have no self-parent link.
- The folder is next to the source app (or next to `portable/` in the packaged distribution). It survives app termination. Download or reopen a saved version through Backups. Each read verifies its SHA-256. A corrupt object is rejected rather than silently replaced.
- A session revision changes every time a database is opened, even for the same hash. Preview and save requests must use the current source hash and revision. Export additionally requires the preview fingerprint for the exact edits; stale tabs cannot write edits against a newly opened source. Multiple separate app instances have separate editing sessions; backups are content-addressed, not a shared editing session.
- Only validated imports and generated database exports are backed up. Unsaved edits remain in memory. The browser controls the actual download destination; the app cannot silently overwrite a USB file. There is no automatic deletion policy.
- Backup files can contain technical identifiers and keys. Do not commit or publish this folder; `.gitignore` excludes it. Copy it to a separate safe location before removing or replacing the app directory. A local backup is not protection against loss of the entire disk.
- The preview uses the same database planning routine as the writer and shows every changed channel number by TV/radio group, with original and destination values. SQL is for analysis only.

The four instructional SVG icons in `web/icons.svg` are original drawings included under the project's MIT license. No external icon font or CDN is required.
