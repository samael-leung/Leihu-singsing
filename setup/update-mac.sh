#!/bin/bash
set -euo pipefail
cd -- "$(dirname "$0")/.."
if [[ "$(uname -s)" != Darwin ]]; then echo '請在 Mac 執行更新。' >&2; exit 1; fi
if [[ ! -x .venv/bin/python ]]; then echo '請先執行 Install-Mac.command。' >&2; exit 1; fi
.venv/bin/python tools/update-mac.py
bash setup/install-mac.sh
