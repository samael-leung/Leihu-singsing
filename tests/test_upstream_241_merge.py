"""Automatic chorus and compact controls retain manual choices and existing data."""
import ctypes
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np
import app as web
import desktop
import pipeline as P


class Upstream241Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root = Path(temp.name); self.lib = self.root / 'library'; self.lib.mkdir()
        for name, value in [('LIB', self.lib), ('CONFIG_PATH', self.root / 'config.json')]:
            p = patch.object(P, name, value); p.start(); self.addCleanup(p.stop)
        P.save_config(dict(P.DEFAULT_CONFIG, queue_paused=True))
        with patch.object(P.threading, 'Thread'):
            self.jobs = P.Jobs(live_safe=True, pipeline=True)
        for name, value in [('jobs', self.jobs), ('SETLIST_FILE', self.root / 'setlist.json')]:
            if hasattr(web, name):
                p = patch.object(web, name, value); p.start(); self.addCleanup(p.stop)
        self.song = self.lib / 'song241'; self.song.mkdir()
        P.write_meta(self.song, dict(id='song241', title='合唱測試', notes=[],
                                   steps={'import': True, 'separate': True, 'pitch': True}, separation='uvr'))
        self.client = web.app.test_client()

    def test_explicit_quality_choices_survive_saves_and_hardware_changes(self):
        for vocal, kara, pitch in [('standard', 'high', 'tiny'), ('high', 'standard', 'full'), ('auto', 'auto', 'auto')]:
            result = self.client.post('/api/config', json=dict(vocal_quality=vocal, karaoke_quality=kara, pitch_model=pitch))
            self.assertEqual(result.status_code, 200)
            cfg = P.load_config()
            self.assertEqual((cfg['vocal_quality'], cfg['karaoke_quality'], cfg['pitch_model']), (vocal, kara, pitch))
            with patch.object(P, 'cuda_ok', return_value=False), patch.object(P, 'hqv_ready', return_value=True), \
                 patch.object(P, 'hq_ready', return_value=True):
                self.assertEqual(P.vocal_model(cfg), P.HQ_VOCAL if vocal == 'high' else cfg['separation_model'])
                self.assertEqual(P.karaoke_model(cfg), P.HQ_KARAOKE if kara == 'high' else cfg['karaoke_model'])

    def test_chorus_switches_once_and_never_overrides_a_user_choice(self):
        self.assertTrue(P._split_note(self.song, {'lines': 12, 'weak': 4}))
        meta = P.read_meta(self.song)
        self.assertEqual(meta['vocal_mode'], 'all'); self.assertTrue(meta['group_auto_pending'])
        self.assertFalse(P._split_note(self.song, {'lines': 12, 'weak': 4}))
        for selected in ('all', None):
            with patch.object(P, 'process_song', return_value=Mock()):
                result = self.client.post('/api/songs/song241/process', json={'vocal_mode': selected, 'steps': ['pitch']})
            self.assertEqual(result.status_code, 200)
            self.assertTrue(P.read_meta(self.song)['vocal_mode_user'])
            self.assertFalse(P._split_note(self.song, {'lines': 12, 'weak': 10}))
            self.assertEqual(P.read_meta(self.song)['vocal_mode'], selected)

    def test_legacy_chorus_scan_waits_for_any_custom_job_and_does_not_duplicate(self):
        P.update_meta(self.song, split_suspect=4, lead_fix=P.LEAD_FIX_V, block_fix=P.BLOCK_FIX_V, lead_fix_lrc=0,
                      notes=[P.SPLIT_NOTE + '：4 句'])
        job = self.jobs.submit('playlist', 'song241', Mock(), label='playlist:fixture')
        with patch.object(P, 'live_status', return_value={'hold': False}), patch.object(web.time, 'sleep'), \
             patch.object(P, 'process_song', return_value=Mock()), patch.object(web, '_setlist_read', return_value={'items': []}):
            web._lead_fix_scan()
            self.assertNotIn('vocal_mode', P.read_meta(self.song))
            self.jobs.state[job]['status'] = 'done'; self.jobs.pending.clear()
            web._lead_fix_scan(); web._lead_fix_scan()
        self.assertEqual(P.read_meta(self.song)['vocal_mode'], 'all')
        self.assertEqual(len(self.jobs.pending), 1)
        self.assertEqual(self.jobs.state[self.jobs.pending[0][0]]['label'], 'leadfix')
        self.assertTrue(self.jobs.paused)

    def test_pending_chorus_analysis_survives_failure_and_clears_only_after_success(self):
        P.update_meta(self.song, vocal_mode='all', group_auto_pending=True)
        with patch.object(P, 'analysis_vocal', return_value=np.zeros(160)), \
             patch.object(P, 'track_pitch', side_effect=RuntimeError('interrupted')):
            with self.assertRaisesRegex(RuntimeError, 'interrupted'):
                P.step_pitch(self.song, P.load_config(), Mock())
        self.assertTrue(P.read_meta(self.song)['group_auto_pending'])
        with patch.object(P, 'analysis_vocal', return_value=np.zeros(160)), \
             patch.object(P, 'track_pitch', return_value=np.array([60., 60.])), \
             patch.object(P, 'segment_notes', return_value=[]), patch.object(P, 'free_gpu'):
            P.step_pitch(self.song, P.load_config(), Mock())
        self.assertNotIn('group_auto_pending', P.read_meta(self.song))
        self.assertEqual(json.loads((self.song / 'pitch.json').read_text())['midi'], [60., 60.])

    def test_dismiss_notes_and_automatic_info_cleanup_keep_warnings_and_song_data(self):
        original = b'[00:01.00]manual text\r\n'; (self.song / 'lyrics.lrc').write_bytes(original)
        P.update_meta(self.song, notes=['已自動套用線上歌詞', '需要修復的錯誤', '保留的提醒'], lyrics_source='manual', lufs=-14, acapella=False)
        result = self.client.get('/api/songs/song241')
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json['notes'], ['需要修復的錯誤', '保留的提醒'])
        result = self.client.post('/api/songs/song241/notes/dismiss', json={'texts': ['需要修復的錯誤']})
        self.assertEqual(result.json['removed'], 1)
        self.assertEqual(P.read_meta(self.song)['notes'], ['保留的提醒'])
        self.assertEqual(self.client.post('/api/notes/dismiss-all', json={}).json['removed'], 1)
        self.assertEqual(self.client.post('/api/notes/dismiss-all', json={}).json['removed'], 0)
        self.assertEqual((self.song / 'lyrics.lrc').read_bytes(), original)
        self.assertEqual(P.read_meta(self.song)['lyrics_source'], 'manual')

    def test_single_instance_uses_win64_handles_and_restores_the_existing_window(self):
        handle = 2 ** 40 + 42; hwnd = 2 ** 40 + 99
        k32 = SimpleNamespace(CreateMutexW=Mock(return_value=handle), GetLastError=Mock(return_value=183), CloseHandle=Mock())
        user32 = SimpleNamespace(FindWindowW=Mock(return_value=hwnd), MessageBoxW=Mock(), IsIconic=Mock(return_value=True),
                                 ShowWindow=Mock(), SetForegroundWindow=Mock())
        with patch.object(desktop.sys, 'platform', 'win32'), patch.object(desktop, '_MUTEX', None), \
             patch.object(ctypes, 'windll', SimpleNamespace(kernel32=k32, user32=user32), create=True):
            self.assertTrue(desktop.already_running())
            user32.ShowWindow.assert_called_once_with(hwnd, 9)
            user32.SetForegroundWindow.assert_called_once_with(hwnd)
            k32.CloseHandle.assert_called_once_with(handle)
            from ctypes import wintypes
            self.assertEqual(user32.SetForegroundWindow.argtypes, [wintypes.HWND])
            self.assertIsNone(desktop._MUTEX)
            k32.GetLastError.return_value = 0
            self.assertFalse(desktop.already_running())
            self.assertEqual(desktop._MUTEX, handle)


if __name__ == '__main__':
    unittest.main()
