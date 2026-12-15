#!/bin/sh
set -eu
ROOT=$(pwd -P)
RUNTIME="$ROOT/.runtime"
UV_VERSION=0.13.9
PY_VERSION=3.12
fail() { printf '\n%s\n%s\n' "$1" 'See START-HERE.md / START-HIER.md. No system installation was made.' >&2; exit 1; }
check_python() { "$1" -I -c 'import sys, sqlite3, http.server; sys.exit(sys.version_info < (3,10))' >/dev/null 2>&1; }
# Portable release bundle: no downloads or Python installation.
if [ -x "$ROOT/portable/VIDAA-Channel-Editor" ]; then exec "$ROOT/portable/VIDAA-Channel-Editor" "$@"; fi
# Reuse a working interpreter unless explicitly testing the bootstrap.
if [ "${VIDAA_FORCE_PORTABLE:-0}" != 1 ]; then
 for name in python3 python; do
  if command -v "$name" >/dev/null 2>&1 && check_python "$name"; then exec "$name" "$ROOT/app.py" "$@"; fi
 done
fi
mkdir -p "$RUNTIME"
export UV_CACHE_DIR="$RUNTIME/cache" UV_PYTHON_INSTALL_DIR="$RUNTIME/python" UV_PYTHON_BIN_DIR="$RUNTIME/bin" UV_NO_CONFIG=1 UV_PYTHON_INSTALL_BIN=0 UV_PYTHON_INSTALL_REGISTRY=0 UV_NO_VERIFY_HASHES=0
UV="$RUNTIME/uv"
if [ ! -x "$UV" ]; then
 [ "${VIDAA_OFFLINE:-0}" != 1 ] || fail 'Offline mode: no usable Python or portable runtime found.'
 case "$(uname -s):$(uname -m)" in
 Linux:x86_64) target=x86_64-unknown-linux-gnu;; Linux:aarch64|Linux:arm64) target=aarch64-unknown-linux-gnu;;
 Darwin:x86_64) target=x86_64-apple-darwin;; Darwin:arm64) target=aarch64-apple-darwin;;
 *) fail 'Unsupported architecture for automatic runtime. Use an existing Python 3.10+ or a matching portable build.';; esac
 printf '%s\n' 'First start: downloading private Python tools (HTTPS). / Erster Start: private Python-Laufzeit wird geladen.'
 tmp=$(mktemp -d "$RUNTIME/download.XXXXXX"); trap 'rm -rf "$tmp"' EXIT HUP INT TERM
 asset="uv-$target.tar.gz"; base="https://github.com/astral-sh/uv/releases/download/$UV_VERSION"
 fetch() { if command -v curl >/dev/null 2>&1; then curl --fail --location --silent --show-error --proto '=https' --proto-redir '=https' --retry 2 --connect-timeout 20 --max-time 300 "$1" -o "$2"; elif command -v wget >/dev/null 2>&1; then wget --https-only --timeout=30 --tries=2 -q -O "$2" "$1"; else fail 'Neither curl nor wget is available. Use a portable release.'; fi; }
 fetch "$base/$asset" "$tmp/$asset" || fail 'Runtime download failed. Check internet access or use a portable release.'
 fetch "$base/$asset.sha256" "$tmp/checksum" || fail 'Checksum download failed. No runtime executed.'
 expected=$(awk 'NR==1 {print $1}' "$tmp/checksum")
 if command -v sha256sum >/dev/null 2>&1; then actual=$(sha256sum "$tmp/$asset" | awk '{print $1}'); elif command -v shasum >/dev/null 2>&1; then actual=$(shasum -a 256 "$tmp/$asset" | awk '{print $1}'); else fail 'No SHA-256 verifier available.'; fi
 [ "${#expected}" -eq 64 ] && [ "$expected" = "$actual" ] || fail 'Runtime checksum mismatch. No runtime executed.'
 tar -xzf "$tmp/$asset" -C "$tmp" "uv-$target/uv" || fail 'Cannot extract runtime.'
 install -m 755 "$tmp/uv-$target/uv" "$UV" || fail 'Cannot save runtime.'
 rm -rf "$tmp"; trap - EXIT HUP INT TERM
fi
find_python() { "$UV" python find --no-project --managed-python --no-python-downloads --offline "$PY_VERSION"; }
py=$(find_python 2>/dev/null || true)
if [ -z "$py" ] || ! check_python "$py"; then
 [ "${VIDAA_OFFLINE:-0}" != 1 ] || fail 'Offline mode: private Python is not ready. Connect once or use a portable build.'
 "$UV" python install --no-bin --no-registry "$PY_VERSION" || fail 'Private Python download failed. Retry online or use a portable build.'
 py=$(find_python) || fail 'Private Python not found.'
 check_python "$py" || fail 'Private Python cannot load SQLite.'
fi
exec "$py" "$ROOT/app.py" "$@"
