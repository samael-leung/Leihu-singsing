#!/bin/bash
cd -- "$(dirname "$0")" || exit 1
bash setup/install-mac.sh
code=$?
if [[ $code != 0 && -t 0 ]]; then read -r -p '安裝失敗；請保留上方訊息。按 Enter 結束。' _; fi
exit "$code"
