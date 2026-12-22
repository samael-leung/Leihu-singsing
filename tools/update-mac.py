"""Verified code-only Mac updates. User libraries, settings and venv are excluded."""
from __future__ import annotations
import hashlib
import io
import json
import os
from pathlib import Path,PurePosixPath
import shutil
import stat
import sys
import time
import urllib.request
import zipfile

BASE='https://raw.githubusercontent.com/samael-leung/Leihu-singsing/refs/heads/macos-upstream/macos-installer/releases/'
LIMIT=100*1024*1024
ROOT_FILES={'README.md','README_MACOS.md','README_UPSTREAM.md','LICENSE.md','SECURITY_UPDATE_2026-10.md','VERSION','MACOS_VERSION',
            'requirements-mac.txt','requirements-mac-common.txt','requirements-mac-arm64.txt','requirements-mac-x86_64.txt',
            'Install-Mac.command','Start-Mac.command','Repair-Mac.command','Update-Mac.command'}


def allowed(name):
    p=PurePosixPath(name)
    if p.is_absolute() or '..' in p.parts or '\\' in name or not p.parts:return False
    if len(p.parts)==1:return name in ROOT_FILES or (p.suffix=='.py' and p.name!='installer.py')
    return p.parts[0] in {'static','tests','tools'} or name in {'setup/install-mac.sh','setup/start-mac.sh','setup/update-mac.sh'}


def package(data):
    z=zipfile.ZipFile(io.BytesIO(data));entries={}
    if len(z.infolist())>5000 or sum(i.file_size for i in z.infolist())>LIMIT:raise ValueError('更新包過大。')
    for info in z.infolist():
        if info.is_dir():continue
        parts=PurePosixPath(info.filename).parts
        if len(parts)<2 or parts[0]!='LeihuLiantai-macOS':raise ValueError('更新包目錄格式不正確。')
        name='/'.join(parts[1:])
        if name in entries or stat.S_ISLNK(info.external_attr>>16):raise ValueError('更新包包含重複檔案或連結。')
        if name!='package-manifest.json' and not allowed(name):raise ValueError('更新包包含程式以外的路徑：'+name)
        entries[name]=z.read(info)
    manifest=json.loads(entries.pop('package-manifest.json'))
    if set(manifest['files'])!=set(entries):raise ValueError('更新包檔案清單不符。')
    for name,content in entries.items():
        if hashlib.sha256(content).hexdigest()!=manifest['files'][name]:raise ValueError('檔案檢查碼不符：'+name)
    return entries


def install(root,data):
    root=root.resolve();entries=package(data)
    backup=root/'logs/mac-update-backups'/time.strftime('%Y%m%d-%H%M%S')
    backup.mkdir(parents=True,exist_ok=False);previous={};done=[]
    for name in entries:
        target=root/name
        if not target.resolve().is_relative_to(root) or target.is_symlink():raise ValueError('目的地不可為外部連結：'+name)
        previous[name]=target.exists()
        if target.exists():
            copy=backup/name;copy.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(target,copy)
    try:
        for name,content in entries.items():
            target=root/name;target.parent.mkdir(parents=True,exist_ok=True);temp=target.with_name(target.name+'.mac-update.tmp')
            temp.write_bytes(content);temp.chmod(0o755 if name.endswith(('.command','.sh')) else 0o644);temp.replace(target);done.append(name)
    except Exception:
        for name in reversed(done):
            target=root/name
            if previous[name]:shutil.copy2(backup/name,target)
            else:target.unlink(missing_ok=True)
        raise
    return backup


def download(manifest):
    asset=manifest['asset'];name=asset['name']
    if '/' in name or not name.startswith('LeihuLiantai-macOS-') or not name.endswith('.zip'):raise ValueError('更新包名稱不正確。')
    if asset['url']!=BASE+name or not 0<asset['size']<=LIMIT:raise ValueError('更新包網址或大小不正確。')
    with urllib.request.urlopen(asset['url'],timeout=60) as r:data=r.read(LIMIT+1)
    if len(data)!=asset['size'] or hashlib.sha256(data).hexdigest()!=asset['sha256']:raise ValueError('下載檢查碼不符，未修改程式。')
    return data


def main():
    if sys.platform!='darwin':raise RuntimeError('請在 Mac 執行更新。')
    root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
    from macos_launcher import existing
    ports=list(range(8765,8775))
    try:ports.append(int(json.loads((root/'logs/mac-server.json').read_text())['port']))
    except (OSError,ValueError,KeyError):pass
    if any(existing(root,p) for p in ports):raise RuntimeError('請先在啟動視窗按 Ctrl+C，關閉練唱台後再更新。')
    with urllib.request.urlopen(BASE+'update.json',timeout=30) as r:manifest=json.load(r)
    backup=install(root,download(manifest));print('Mac 程式已更新。舊程式備份：',backup)


if __name__=='__main__':
    try:main()
    except Exception as e:print('更新失敗：'+str(e),file=sys.stderr);raise SystemExit(1)
