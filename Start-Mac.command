#!/bin/bash
cd -- "$(dirname "$0")" || exit 1
bash setup/start-mac.sh
code=$?
if [[ $code != 0 && -t 0 ]]; then read -r -p '啟動失敗。按 Enter 結束。' _; fi
exit "$code"
