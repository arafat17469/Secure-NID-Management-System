#!/bin/bash
# NID System Launcher Script (cross-platform helper for Unix-like systems)

set -euo pipefail
cd "$(dirname "$0")"

# Remove Snap GTK environment conflicts
unset GTK_PATH GTK_EXE_PREFIX GTK_MODULES GTK_IM_MODULE_FILE || true

# If binary not present, try to build it (requires gcc/clang and deps)
if [ -x ./build_and_run ]; then
	echo "Found C helper ./build_and_run — using it to build+run the app"
	./build_and_run "$@"
	exit $?
fi

if [ ! -x ./nid_system ]; then
	echo "nid_system binary not found — attempting to build..."
	if command -v pkg-config >/dev/null 2>&1; then
		CFLAGS=$(pkg-config --cflags gtk+-3.0 || true)
		LIBS=$(pkg-config --libs gtk+-3.0 || true)
	else
		CFLAGS=""
		LIBS="-lgtk-3"
	fi

	gcc nid_system.c -o nid_system $CFLAGS $LIBS -lsqlite3 -lssl -lcrypto -lqrencode || {
		echo "Build failed. Please install dependencies listed in README.md and try again." >&2
		exit 1
	}
fi

# Run the application
./nid_system
