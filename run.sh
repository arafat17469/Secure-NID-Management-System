#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
umask 077
: "${NID_DATA_KEY:?Set NID_DATA_KEY before starting the demo}"
flags=$(pkg-config --cflags --libs gtk+-3.0 sqlite3 openssl libqrencode)
cc nid_system.c -o nid_system $flags
exec ./nid_system "$@"
