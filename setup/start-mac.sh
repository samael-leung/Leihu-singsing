#!/bin/bash
set -euo pipefail
cd -- "$(dirname "$0")/.."
if [[ "$(uname -s)" != Darwin ]]; then echo '請在 Mac 執行此啟動程式。' >&2; exit 1; fi
arch=$(uname -m)
case "$arch" in
  arm64) export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH" ;;
  x86_64) export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH" ;;
  *) echo '需要 Apple Silicon 或 Intel Mac。' >&2; exit 1 ;;
esac
if [[ "$(sysctl -in sysctl.proc_translated 2>/dev/null || true)" == 1 ]]; then echo '請以原生 Terminal 啟動，不要使用 Rosetta。' >&2; exit 1; fi
if [[ ! -x .venv/bin/python ]]; then echo '尚未安裝，請先執行 Install-Mac.command。' >&2; exit 1; fi
.venv/bin/python -c 'import platform,sys; assert platform.machine()==sys.argv[1], "Python 架構不同，請執行 Repair-Mac.command"' "$arch"
exec .venv/bin/python macos_launcher.py --mode "${1:-app}"
