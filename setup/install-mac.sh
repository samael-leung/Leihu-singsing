#!/bin/bash
set -euo pipefail
cd -- "$(dirname "$0")/.."
if [[ "$(uname -s)" != Darwin ]]; then echo '此安裝程式需要 macOS。' >&2; exit 1; fi
mac_version=$(sw_vers -productVersion)
if (( ${mac_version%%.*} < 14 )); then echo '請使用 macOS 14 或更新版本。' >&2; exit 1; fi
arch=$(uname -m)
case "$arch" in
  arm64) export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH" ;;
  x86_64) export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH" ;;
  *) echo "不支援的 Mac 晶片：$arch" >&2; exit 1 ;;
esac
if [[ "$(sysctl -in sysctl.proc_translated 2>/dev/null || true)" == 1 ]]; then
  echo '目前正透過 Rosetta 執行。請使用原生 Apple Silicon Terminal 再安裝。' >&2; exit 1
fi
if ! command -v brew >/dev/null; then echo '請先從 https://brew.sh 安裝 Homebrew，再執行安裝。' >&2; exit 1; fi
if ! xcode-select -p >/dev/null 2>&1; then echo '請先執行 xcode-select --install 並完成安裝。' >&2; exit 1; fi
prefix=$(brew --prefix)
if [[ "$arch" == arm64 && "$prefix" == /usr/local ]]; then echo 'Apple Silicon 請使用 /opt/homebrew 的原生 Homebrew。' >&2; exit 1; fi
if [[ "$arch" == x86_64 && "$prefix" == /opt/homebrew ]]; then echo 'Intel Mac 請使用原生 Intel Homebrew。' >&2; exit 1; fi
mkdir -p logs
printf 'Mac 安裝：%s / %s\n' "$arch" "$mac_version"
export HOMEBREW_NO_AUTO_UPDATE=1
for formula in python@3.11 ffmpeg cmake pkg-config libsndfile libsamplerate; do
  if ! brew list --versions "$formula" >/dev/null 2>&1; then brew install "$formula"; fi
done
mac_python="$(brew --prefix python@3.11)/bin/python3.11"
"$mac_python" -c 'import platform,sys; assert sys.version_info[:2]==(3,11); assert platform.machine()==sys.argv[1], "Homebrew Python 與晶片不符"' "$arch"
if [[ -d .venv ]] && ! .venv/bin/python -c 'import platform,sys; assert sys.version_info[:2]==(3,11) and platform.machine()==sys.argv[1]' "$arch" 2>/dev/null; then
  if [[ "${1:-}" == --repair ]]; then mv .venv ".venv.backup-$(date +%Y%m%d-%H%M%S)";
  else echo '現有 .venv 的 Python 或晶片不同；請用 Repair-Mac.command 重建套件環境。歌曲與設定會保留。' >&2; exit 1; fi
fi
if [[ ! -d .venv ]]; then "$mac_python" -m venv .venv; fi
.venv/bin/python -m pip install --upgrade pip wheel
# diffq/samplerate build against the selected native Torch/NumPy, not a second isolated Torch.
if [[ "$arch" == arm64 ]]; then torch_packages=(torch==2.8.0 torchaudio==2.8.0 torchvision==0.23.0);
else torch_packages=(torch==2.2.2 torchaudio==2.2.2 torchvision==0.17.2); fi
.venv/bin/python -m pip install numpy==1.26.4 'setuptools<81' Cython==0.29.37 cffi "${torch_packages[@]}"
.venv/bin/python -m pip install --no-build-isolation -r "requirements-mac-${arch}.txt"
.venv/bin/python -m pip check
.venv/bin/python tools/check-mac-runtime.py
printf '\n安裝完成。雙擊 Start-Mac.command，或執行 bash setup/start-mac.sh。\n'
printf '套件環境與 CPU 分軌已準備；模型會在首次使用功能時下載，不會重做已有歌曲。\n'
