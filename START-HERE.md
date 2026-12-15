# VIDAA Channel Editor – quick start

1. Extract the entire ZIP to a writable folder; do not run inside the archive.
2. Windows: double-click `Start-Windows.bat`. Linux: run `Start-Linux.sh` (allow execution in file properties if necessary, or run `sh Start-Linux.sh`). macOS: open `Start-macOS.command` (Finder context menu Open if appropriate, or `sh Start-macOS.command`).
3. Your default browser opens automatically. If not, copy the displayed local URL into it.
4. Open and sort your list, download a new database, then use **Quit** in the app. Back up your original before importing on the TV.

The starter prefers a bundled portable executable, then a working Python 3.10+ with SQLite, then downloads a pinned uv tool and private Python 3.12 runtime over HTTPS. The uv archive is checked against its published SHA-256 checksum. All runtime files stay in `.runtime` beside the application. No admin rights, sudo, global PATH changes or Python registry registration. Internet and disk space are needed only when the private runtime must be downloaded. Subsequent starts work offline. TV data never goes to download providers.

For a first launch without internet, use a matching portable release when available or a previously prepared complete folder on the same platform. If startup fails, check that the ZIP was fully extracted, the folder is writable and GitHub downloads are accessible. Do not disable security software. Advanced options: `VIDAA_OFFLINE=1` blocks bootstrap downloads; `VIDAA_FORCE_PORTABLE=1` skips system Python; `--no-browser` prints the local URL only.

Portable release archives are not included in this source ZIP; the GitHub build workflow is prepared. Delete the extracted folder to remove the app and private runtime (save your own exports first). [German instructions](START-HIER.md).

**Your backups:** The app stores validated originals and generated TV files in `backups/`. Use Backups in the browser to reopen or download earlier files. Copy this folder to a safe location before replacing or deleting the application directory.
