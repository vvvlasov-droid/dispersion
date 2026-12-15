#!/bin/sh
cd "$(dirname "$0")" || exit 1
export DISPERSION_HOME="$PWD"
export TMPDIR="$PWD/work/tmp"
mkdir -p "$TMPDIR"
exec "$PWD/dist/Dispersion-x86_64.AppImage" --appimage-extract-and-run "$@"
