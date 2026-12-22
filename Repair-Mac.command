#!/bin/bash
cd -- "$(dirname "$0")" || exit 1
bash setup/install-mac.sh --repair
code=$?
if [[ $code != 0 && -t 0 ]]; then read -r -p '修復失敗。按 Enter 結束。' _; fi
exit "$code"
