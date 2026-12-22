"""Idle background music: local folder streaming and one player across app windows."""
from __future__ import annotations

import hashlib
import json
import math
import threading
import time
from pathlib import Path

from flask import abort, jsonify, request, send_file
import pipeline as P

EXTENSIONS = {'.mp3', '.wav', '.ogg', '.m4a', '.flac', '.aac', '.opus', '.mp4'}
LEASE_SECONDS = 5


class BackgroundMusic:
    def __init__(self, root: Path):
        self.root = root
        self.file = root / 'background-music.json'
        self.lock = threading.RLock()
        self.sessions = {}
        self.owner = None
        self.tracks = {}

    def settings(self):
        result = dict(enabled=False, folder=str(self.root / 'background-music'), volume=.2)
        try:
            data = json.loads(self.file.read_text('utf-8'))
            if isinstance(data, dict):
                result.update({k: data[k] for k in result if k in data})
        except (OSError, ValueError):
            pass
        return self.validate(result)

    @staticmethod
    def validate(data):
        if not isinstance(data.get('enabled'), bool):
            raise P.UserError('背景音樂開關必須是開啟或關閉。')
        folder, volume = data.get('folder'), data.get('volume')
        if not isinstance(folder, str) or not folder.strip() or '\0' in folder:
            raise P.UserError('請選擇背景音樂資料夾，或貼上完整路徑。')
        if isinstance(volume, bool) or not isinstance(volume, (int, float)) or not math.isfinite(volume) or not 0 <= volume <= 1:
            raise P.UserError('背景音樂音量必須介於 0 到 100%。')
        return dict(enabled=data['enabled'], folder=folder.strip(), volume=float(volume))

    def version(self):
        try:
            return str(self.file.stat().st_mtime_ns)
        except OSError:
            return '0'

    def scan(self, cfg):
        folder = Path(cfg['folder']).expanduser().resolve()
        self.tracks = {}
        if not folder.is_dir():
            return [], '資料夾不存在；啟用預設資料夾後會自動建立。'
        try:
            files = sorted((p for p in folder.rglob('*') if p.suffix.lower() in EXTENSIONS),
                           key=lambda p: str(p.relative_to(folder)).casefold())
            for path in files:
                resolved = path.resolve()
                if not resolved.is_relative_to(folder) or not resolved.is_file():
                    continue
                relative = path.relative_to(folder).as_posix()
                token = hashlib.sha256((str(folder) + '\0' + relative).encode()).hexdigest()[:24]
                self.tracks[token] = dict(path=path, folder=folder, name=relative)
        except OSError as e:
            raise P.UserError('無法讀取背景音樂資料夾，請確認路徑與讀取權限。') from e
        return [dict(id=k, name=v['name'], url='/api/background-music/audio/' + k) for k,v in self.tracks.items()], ''

    def state(self):
        with self.lock:
            cfg = self.settings()
            tracks, warning = self.scan(cfg)
            return dict(**cfg, tracks=tracks, warning=warning, version=self.version())

    def save(self, body):
        if not isinstance(body, dict):
            raise P.UserError('背景音樂設定格式不正確。')
        with self.lock:
            cfg = self.validate(dict(self.settings(), **{k:body[k] for k in ('enabled','folder','volume') if k in body}))
            folder = Path(cfg['folder']).expanduser()
            if not folder.is_absolute():
                raise P.UserError('請貼上背景音樂資料夾的完整路徑。')
            if cfg['enabled'] and folder.resolve() == (self.root/'background-music').resolve():
                folder.mkdir(parents=True, exist_ok=True)
            if folder.exists() and not folder.is_dir():
                raise P.UserError('請選擇資料夾，不能選擇單一檔案。')
            if cfg['enabled'] and not folder.is_dir():
                raise P.UserError('找不到背景音樂資料夾，請先建立資料夾或選擇現有資料夾。')
            cfg['folder'] = str(folder.resolve())
            P.atomic_write_text(self.file, json.dumps(cfg, ensure_ascii=False, indent=1))
            return self.state()

    def session(self, body):
        if not isinstance(body, dict):
            raise P.UserError('背景音樂播放狀態格式不正確。')
        name, seq, busy = body.get('session'), body.get('seq'), body.get('busy')
        if not isinstance(name, str) or not 1 <= len(name) <= 100 or isinstance(seq, bool) or not isinstance(seq,int) or seq < 0 or not isinstance(busy,bool):
            raise P.UserError('背景音樂播放狀態格式不正確。')
        with self.lock:
            now = time.monotonic()
            self.sessions = {k:v for k,v in self.sessions.items() if now-v['at'] < LEASE_SECONDS}
            previous = self.sessions.get(name)
            if previous is None or seq > previous['seq']:
                if body.get('close') is True:
                    self.sessions.pop(name, None)
                else:
                    self.sessions[name] = dict(seq=seq, busy=busy, at=now)
            if self.owner not in self.sessions:
                self.owner = next(iter(self.sessions), None)
            active = any(s['busy'] for s in self.sessions.values())
            cfg = self.settings()
            return dict(allowed=cfg['enabled'] and not active and self.owner == name and name in self.sessions,
                        busy=active, enabled=cfg['enabled'], version=self.version())

    def audio(self, token):
        with self.lock:
            row = self.tracks.get(token)
            if row is None:
                self.scan(self.settings())
                row = self.tracks.get(token)
            folder = Path(self.settings()['folder']).expanduser().resolve()
            if row is None or row['folder'] != folder:
                abort(404)
            path = row['path'].resolve()
            if not path.is_relative_to(folder) or not path.is_file():
                abort(404)
        return send_file(path, conditional=True, max_age=0)


def register(app, manager):
    app.add_url_rule('/api/background-music', 'background_music_get', lambda: jsonify(manager.state()))
    app.add_url_rule('/api/background-music', 'background_music_save', lambda: jsonify(manager.save(request.get_json(force=True))), methods=['POST'])
    app.add_url_rule('/api/background-music/session', 'background_music_session', lambda: jsonify(manager.session(request.get_json(force=True))), methods=['POST'])
    app.add_url_rule('/api/background-music/audio/<token>', 'background_music_audio', manager.audio)
