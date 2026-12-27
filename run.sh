#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
umask 077

packages=(gtk+-3.0 sqlite3 openssl libqrencode)
flags=$(pkg-config --cflags --libs "${packages[@]}")
read -r -a options <<< "$flags"
compiler=${CC:-gcc}
"$compiler" -std=gnu11 nid_system.c -o nid_system "${options[@]}"
if [[ ${1:-} == --check ]]; then
    "$compiler" -std=c11 -Wall -Wextra -Werror test_dob.c -o test_dob
    "$compiler" -std=c11 -Wall -Wextra -Werror build_and_run.c -o build_and_run
    ./test_dob
    echo "Registry and launcher built. Date tests passed."
    exit 0
fi
: "${NID_DATA_KEY:?Set NID_DATA_KEY before starting the demo}"
exec ./nid_system "$@"
