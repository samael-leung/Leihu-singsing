"""Native macOS adapters. Heavy models stay in the upstream isolated CPU worker."""
from __future__ import annotations
import hmac
import json
import os
import platform
import subprocess
import sys
import threading
import time
from pathlib import Path

ARCHES = ('arm64','x86_64')
BRANCH_URL = 'https://github.com/samael-leung/Leihu-singsing/tree/macos-upstream'
DOWNLOAD_URL = 'https://github.com/samael-leung/Leihu-singsing/archive/refs/heads/macos-upstream.zip'


def architecture(machine=None):
    machine = machine or platform.machine()
    if machine not in ARCHES:
        raise RuntimeError('Mac 版本支援原生 Apple Silicon arm64 與 Intel x86_64。')
    return machine


def cpu_separator(base):
    """Both pinned Separator APIs call this hook before constructing model sessions."""
    class MacCPUSeparator(base):
        def __init__(self, *args, **kwargs):
            params = dict(kwargs.get('mdxc_params') or {})
            if params.get('batch_size') is None:
                params['batch_size'] = 1
            kwargs.update(mdxc_params=params, use_autocast=False)
            super().__init__(*args, **kwargs)

        def setup_accelerated_inferencing_device(self):
            import torch
            self.torch_device = self.torch_device_cpu = torch.device('cpu')
            self.torch_device_mps = None
            self.onnx_execution_provider = ['CPUExecutionProvider']
            self.use_autocast = False
    return MacCPUSeparator


def app_browser():
    for root in (Path.home()/'Applications', Path('/Applications')):
        for bundle, binary in [('Google Chrome.app','Google Chrome'),('Microsoft Edge.app','Microsoft Edge'),('Brave Browser.app','Brave Browser')]:
            p=root/bundle/'Contents/MacOS'/binary
            if p.is_file():
                return str(p)
    return None


def open_app(url, root):
    browser=app_browser()
    if browser:
        subprocess.Popen([browser,'--app='+url,'--user-data-dir='+str(root/'.appwin'),'--window-size=1380,920',
                          '--no-first-run','--no-default-browser-check','--autoplay-policy=no-user-gesture-required'],
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    else:
        subprocess.Popen(['/usr/bin/open',url])
    return bool(browser)


def reveal(path):
    subprocess.Popen(['/usr/bin/open','-R',str(path)])


def choose_folder(start):
    start=Path(start).expanduser() if start else Path.home()
    if not start.is_dir():
        start=Path.home()
    script='on run argv\nset p to choose folder with prompt "選擇資料夾" default location (POSIX file (item 1 of argv))\nreturn POSIX path of p\nend run'
    result=subprocess.run(['/usr/bin/osascript','-e',script,str(start)],capture_output=True,text=True,timeout=180)
    if result.returncode:
        if '-128' in result.stderr:
            return ''
        raise RuntimeError('無法開啟資料夾選擇視窗；也可以直接貼上完整路徑。')
    return result.stdout.strip()


def running_apps(names):
    aliases={'obs64.exe':'obs','obs32.exe':'obs','streamlabs obs.exe':'streamlabs','vtube studio.exe':'vtube studio',
             'obs.app':'obs','streamlabs desktop.app':'streamlabs','vtube studio.app':'vtube studio'}
    try:
        result=subprocess.run(['/bin/ps','-axo','comm='],capture_output=True,text=True,timeout=5)
        if result.returncode:
            return None
        actual={Path(line.strip()).name.casefold() for line in result.stdout.splitlines()}
        return [n for n in names if aliases.get(n.casefold(),Path(n).stem.casefold()) in actual]
    except (OSError,subprocess.TimeoutExpired):
        return None


def volumes():
    import shutil
    roots=[Path('/'),*(p for p in Path('/Volumes').glob('*') if p.is_dir())]
    out=[]
    for path in roots:
        try:
            usage=shutil.disk_usage(path)
            out.append(dict(path=str(path).rstrip("/")+"/",free=usage.free,total=usage.total))
        except OSError:
            pass
    return out


class HotkeyCommands:
    """Deliver a global key only to the most recently focused practice window."""
    def __init__(self):
        self.lock=threading.Lock();self.clients={};self.owner=None;self.seq=0;self.events=[]
    def poll(self,client,after,focused):
        with self.lock:
            now=time.monotonic();self.clients={k:v for k,v in self.clients.items() if now-v<10}
            self.clients[client]=now
            if focused or self.owner not in self.clients:self.owner=client
            return dict(seq=self.seq,commands=[e for e in self.events if e['seq']>after and e['target']==client])
    def send(self,action):
        with self.lock:
            self.seq+=1;self.events.append(dict(seq=self.seq,target=self.owner,action=action));self.events=self.events[-50:]


def register(app, root):
    from flask import request,jsonify,abort
    import hotkeys as HK
    commands=HotkeyCommands()
    @app.get('/api/mac/platform')
    def mac_platform():
        return jsonify(macos=sys.platform=='darwin',architecture=platform.machine(),download=DOWNLOAD_URL,port_build=(root/'MACOS_VERSION').read_text().strip())
    @app.post('/api/mac/pick-folder')
    def mac_pick_folder():
        if sys.platform!='darwin':abort(404)
        body=request.get_json(force=True) or {}
        try:return jsonify(path=choose_folder(str(body.get('start') or '')))
        except (RuntimeError,subprocess.TimeoutExpired) as e:return jsonify(error=str(e)),400
    @app.get('/api/mac/hotkeys/poll')
    def mac_key_poll():
        client=request.args.get('client','')[:100]
        if not client:return jsonify(error='缺少視窗代號'),400
        try:after=int(request.args.get('after','0'))
        except ValueError:return jsonify(error='無效的指令序號'),400
        return jsonify(commands.poll(client,after,request.args.get('focused')=='1'))
    @app.post('/api/mac/hotkeys/send')
    def mac_key_send():
        token=os.environ.get('LEIHU_MAC_HOTKEY_TOKEN','')
        if not token or not hmac.compare_digest(request.headers.get('X-Leihu-Mac-Token',''),token):abort(403)
        body=request.get_json(force=True) or {};action=body.get('action')
        if action not in HK.ACTION_IDS:return jsonify(error='未知的快捷鍵'),400
        commands.send(action);return jsonify(ok=True)
