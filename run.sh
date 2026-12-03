#!/usr/bin/env bash
# Run the MovieJavan shell from the source tree.
set -euo pipefail
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export PYTHONPATH="$root${PYTHONPATH:+:$PYTHONPATH}"
exec python3 -m moviejavan "$@"
