#!/bin/sh
# No sudo, no system package changes. Run from the extracted folder.
set -eu
cd "$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
exec sh launchers/start-unix.sh "$@"
