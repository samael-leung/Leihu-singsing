"""Quartz global shortcuts; keeps the upstream action names and user bindings."""
from __future__ import annotations
import argparse
import json
import os
import signal
import sys
import time
from pathlib import Path
from urllib.request import Request,urlopen
import hotkeys as H

ROOT=Path(__file__).resolve().parent
CODES={
 'A':0,'S':1,'D':2,'F':3,'H':4,'G':5,'Z':6,'X':7,'C':8,'V':9,'B':11,
 'Q':12,'W':13,'E':14,'R':15,'Y':16,'T':17,'1':18,'2':19,'3':20,'4':21,'6':22,'5':23,
 'Equal':24,'9':25,'7':26,'Minus':27,'8':28,'0':29,'BracketRight':30,'O':31,'U':32,
 'BracketLeft':33,'I':34,'P':35,'Enter':36,'L':37,'J':38,'Quote':39,'K':40,'Semicolon':41,
 'Backslash':42,'Comma':43,'Slash':44,'N':45,'M':46,'Period':47,'Space':49,'Backquote':50,
 'NumDecimal':65,'NumMultiply':67,'NumAdd':69,'NumDivide':75,'NumSubtract':78,
 'Num0':82,'Num1':83,'Num2':84,'Num3':85,'Num4':86,'Num5':87,'Num6':88,'Num7':89,'Num8':91,'Num9':92,
 'F1':122,'F2':120,'F3':99,'F4':118,'F5':96,'F6':97,'F7':98,'F8':100,'F9':101,'F10':109,
 'F11':103,'F12':111,'F13':105,'F14':107,'F15':113,'F16':106,'F17':64,'F18':79,'F19':80,'F20':90,
 'Home':115,'PageUp':116,'Delete':117,'End':119,'PageDown':121,'Left':123,'Right':124,'Down':125,'Up':126}
MODIFIERS={'Ctrl':1<<18,'Alt':1<<19,'Shift':1<<17,'Win':1<<20}
MASK=sum(MODIFIERS.values())


def combo(value):
    if not H.parse(value):return None
    *mods,key=[p.strip() for p in value.split('+') if p.strip()]
    if key not in CODES:return None
    return sum(MODIFIERS[m] for m in mods),CODES[key]


def bindings(cfg,paused=False):
    result={};failed=[]
    if cfg.get('global_hotkeys') is False or paused:return result,failed
    for action,value in H.current(cfg).items():
        if not value:continue
        parsed=combo(value)
        if parsed:result[parsed]=action
        else:failed.append(action)
    return result,failed


def send(port,action):
    data=json.dumps(dict(action=action)).encode()
    req=Request(f'http://127.0.0.1:{port}/api/mac/hotkeys/send',data=data,
                headers={'Content-Type':'application/json','X-Leihu-Mac-Token':os.environ.get('LEIHU_MAC_HOTKEY_TOKEN','')})
    with urlopen(req,timeout=2) as response:response.read()


def main(argv=None):
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,required=True);parser.add_argument('--parent',type=int,required=True);args=parser.parse_args(argv)
    if sys.platform!='darwin':return 1
    import Quartz as Q
    running=True;mapping={};tap=None;last=None;last_permission=0
    def done(*_):
        nonlocal running
        running=False
    signal.signal(signal.SIGTERM,done);signal.signal(signal.SIGINT,done)
    def callback(proxy,kind,event,ref):
        if kind in (Q.kCGEventTapDisabledByTimeout,Q.kCGEventTapDisabledByUserInput):
            if tap:Q.CGEventTapEnable(tap,True)
            return event
        action=mapping.get((int(Q.CGEventGetFlags(event))&MASK,int(Q.CGEventGetIntegerValueField(event,Q.kCGKeyboardEventKeycode))))
        if not action:return event
        if not Q.CGEventGetIntegerValueField(event,Q.kCGKeyboardEventAutorepeat):
            # Never block the system event-tap thread on an HTTP response.
            import threading
            def deliver():
                try:send(args.port,action)
                except Exception:pass
            threading.Thread(target=deliver,daemon=True).start()
        return None
    try:
        while running:
            try:os.kill(args.parent,0)
            except OSError:break
            try:cfg=json.loads((ROOT/'config.json').read_text('utf-8'))
            except (OSError,ValueError):cfg={}
            try:paused=time.time()-(ROOT/'.hotkeys_pause').stat().st_mtime<120
            except OSError:paused=False
            mapping,failed=bindings(cfg,paused)
            if mapping and tap is None and time.monotonic()-last_permission>5:
                last_permission=time.monotonic()
                tap=Q.CGEventTapCreate(Q.kCGSessionEventTap,Q.kCGHeadInsertEventTap,Q.kCGEventTapOptionDefault,
                                      Q.CGEventMaskBit(Q.kCGEventKeyDown),callback,None)
                if tap:
                    source=Q.CFMachPortCreateRunLoopSource(None,tap,0)
                    Q.CFRunLoopAddSource(Q.CFRunLoopGetCurrent(),source,Q.kCFRunLoopCommonModes);Q.CGEventTapEnable(tap,True)
            reason='' if tap or not mapping else '請在 macOS 隱私權與安全性允許 Terminal／Python 的輔助使用與輸入監控，然後重新啟動。'
            ok=list(mapping.values()) if tap else []
            status=dict(ok=ok,failed=failed+([] if tap else list(mapping.values())),reason=reason)
            signature=json.dumps(status,sort_keys=True)
            if signature!=last:
                last=signature
                temp=ROOT/'hotkeys_status.json.tmp';temp.write_text(json.dumps(dict(status,at=time.time()),ensure_ascii=False),'utf-8');temp.replace(ROOT/'hotkeys_status.json')
            Q.CFRunLoopRunInMode(Q.kCFRunLoopDefaultMode,.3,False)
    finally:
        if tap:Q.CGEventTapEnable(tap,False)
    return 0
if __name__=='__main__':raise SystemExit(main())
