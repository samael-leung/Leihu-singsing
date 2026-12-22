#!/bin/bash
cd -- "$(dirname "$0")" || exit 1
bash setup/update-mac.sh
code=$?
if [[ $code != 0 && -t 0 ]]; then read -r -p '更新未完成，歌曲與設定保留。按 Enter 結束。' _; fi
exit "$code"
