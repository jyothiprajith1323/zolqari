#!/bin/bash
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
if ! python3 -I -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
    echo 'Codex Advisor requires Python 3.11 or newer.' >&2
    exit 2
fi
exec python3 -I -B "$here/manage.py" uninstall "$@"
