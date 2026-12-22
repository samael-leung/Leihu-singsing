"""Native Mac launcher with safe server reuse, readiness checks and child cleanup."""
from __future__ import annotations
import argparse
import contextlib
import fcntl
import json
import os
import secrets
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen
import macos_runtime as M

ROOT=Path(__file__).resolve().parent


def existing(root,port):
    try:
        with urlopen(f'http://127.0.0.1:{port}/api/status',timeout=.6) as r:data=json.load(r)
        return Path(data.get('root','')).resolve()==root.resolve()
    except Exception:return False


def choose_port(root,preferred=8765):
    cached=[]
    try:cached=[int(json.loads((root/"logs/mac-server.json").read_text())["port"])]
    except (OSError,ValueError,KeyError):pass
    for port in [*cached,*range(preferred,preferred+10)]:
        if existing(root,port):return port,True
    for port in [*range(preferred,preferred+10),0]:
        with socket.socket() as sock:
            try:sock.bind(('127.0.0.1',port));return sock.getsockname()[1],False
            except OSError:pass
    raise RuntimeError('找不到可用的本機連接埠。')


def wait_ready(root,port,proc,timeout=120):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if proc.poll() is not None:raise RuntimeError('練唱台伺服器啟動失敗，請查看 logs/mac-server.log。')
        if existing(root,port):return
        time.sleep(.25)
    raise RuntimeError('伺服器啟動逾時，請查看 logs/mac-server.log。')


def stop(proc):
    if proc is None or proc.poll() is not None:return
    try:
        os.killpg(proc.pid,signal.SIGTERM);proc.wait(timeout=8)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid,signal.SIGKILL);proc.wait(timeout=3)
    except ProcessLookupError:pass


def main(argv=None):
    parser=argparse.ArgumentParser();parser.add_argument('--mode',choices=['app','browser','desktop','server'],default='app');parser.add_argument('--no-hotkeys',action='store_true');args=parser.parse_args(argv)
    if sys.platform!='darwin':raise RuntimeError('請使用 Mac 啟動器。')
    M.architecture();os.chdir(ROOT);(ROOT/'logs').mkdir(exist_ok=True)
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):signal.signal(sig,lambda *_:(_ for _ in ()).throw(KeyboardInterrupt()))
    proc=helper=None
    env=dict(os.environ,LEIHU_MAC_HOTKEY_TOKEN=secrets.token_urlsafe(32),PYTHONUNBUFFERED='1')
    try:
        with open(ROOT/'logs/mac-launch.lock','a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            port,reuse=choose_port(ROOT);env['LIANTAI_PORT']=str(port);url=f'http://127.0.0.1:{port}/'
            if not reuse:
                with open(ROOT/'logs/mac-server.log','a',buffering=1) as log:
                    proc=subprocess.Popen([sys.executable,str(ROOT/'app.py'),'--no-browser','--parent-pid',str(os.getpid())],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
                wait_ready(ROOT,port,proc)
                (ROOT/"logs/mac-server.json").write_text(json.dumps(dict(port=port,pid=proc.pid)))
                if not args.no_hotkeys:
                    with open(ROOT/'logs/mac-hotkeys.log','a',buffering=1) as log:
                        helper=subprocess.Popen([sys.executable,str(ROOT/'macos_hotkeys.py'),'--port',str(port),'--parent',str(os.getpid())],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            fcntl.flock(lock,fcntl.LOCK_UN)
        print('雷虎練唱台 macOS：'+url,flush=True)
        if args.mode=='desktop':subprocess.run([sys.executable,str(ROOT/'desktop.py')],env=env,cwd=ROOT,check=True)
        elif args.mode=='browser':subprocess.Popen(['/usr/bin/open',url])
        elif args.mode=='app':M.open_app(url,ROOT)
        if proc and args.mode!='desktop':
            print('按 Ctrl+C 可停止這份練唱台。重複開啟會沿用同一份伺服器。',flush=True)
            proc.wait()
    except KeyboardInterrupt:pass
    finally:
        stop(helper);stop(proc)
    return 0


if __name__=='__main__':
    try:raise SystemExit(main())
    except Exception as e:print(str(e),file=sys.stderr);raise SystemExit(1)
