"""Safe legacy repairs, lyric timing fingerprints, and durable idle recovery."""
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np
import app as web
import pipeline as P


class Upstream236Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root = Path(temp.name); self.lib = self.root / 'library'; self.lib.mkdir()
        for name, value in [('ROOT', self.root), ('LIB', self.lib), ('CONFIG_PATH', self.root / 'config.json'),
                            ('_S2TW', None), ('_SIMP_CACHE', {})]:
            p = patch.object(P, name, value); p.start(); self.addCleanup(p.stop)
        P.save_config(dict(P.DEFAULT_CONFIG, queue_paused=True, ai_mode='api', api_provider='openai', openai_api_key='fixture-key'))
        self.jobs = self.fresh_jobs()
        ready = threading.Event(); ready.set()
        for name, value in [('jobs', self.jobs), ('QUEUE_FILE', self.root / 'queue.json'), ('_QUEUE_READY', ready)]:
            p = patch.object(web, name, value); p.start(); self.addCleanup(p.stop)
        self.song = self.make_song('song236')

    def fresh_jobs(self):
        with patch.object(P.threading, 'Thread'):
            return P.Jobs(live_safe=True, pipeline=True)

    def make_song(self, sid, **extra):
        d = self.lib / sid; d.mkdir()
        meta = dict(id=sid, title=sid, steps={'import': True}, notes=[])
        meta.update(extra); P.write_meta(d, meta); return d

    def test_lead_recovery_only_moves_sung_ranges(self):
        lead = np.zeros(4000, dtype=np.float32); back = np.ones_like(lead)
        gain, sec, _ = P._lead_gap_gain(lead, back, 100, [(5, 10), (20, 24)])
        self.assertIsNotNone(gain); self.assertGreater(sec, 5)
        self.assertGreater(gain[700], .9); self.assertEqual(gain[3500], 0)
        self.assertIsNone(P._lead_gap_gain(lead, back, 100)[0])

    def test_undo_preserves_sung_lead_and_the_summed_audio(self):
        (self.song / 'lead.flac').touch(); (self.song / 'back.flac').touch()
        lead = np.ones((2, 3000), dtype=np.float32); back = np.zeros_like(lead); saved = {}
        with patch.object(P, 'SR', 100), patch.object(P, 'read_audio', side_effect=[lead, back]), \
             patch.object(P, '_lyric_spans', return_value=[(8, 12)]), \
             patch.object(P, 'save_stem', side_effect=lambda d, k, y: saved.update({k: y})):
            self.assertGreater(P.undo_misplaced_lead(self.song), 10)
        np.testing.assert_allclose(saved['lead'] + saved['back'], lead + back)
        self.assertEqual(saved['lead'][0, 1000], 1)
        self.assertEqual(saved['lead'][0, 2500], 0)
        self.assertEqual(saved['back'][0, 2500], 1)

    def test_only_pre_v3_songs_that_were_previously_moved_get_undo(self):
        for version, seconds, undo in [(2, 8, True), (2, 0, False), (3, 8, False)]:
            P.update_meta(self.song, lead_fix=version, lead_fix_sec=seconds)
            with patch.object(P, 'undo_misplaced_lead', return_value=2) as restore, \
                 patch.object(P, 'fix_lead_gaps', return_value=0), patch.object(P, 'step_pitch') as pitch:
                P.lead_fix_job('song236')(Mock())
            self.assertEqual(restore.call_count, int(undo)); self.assertEqual(pitch.call_count, int(undo))

    def test_text_only_edits_do_not_trigger_audio_repair_but_timing_edits_do(self):
        lrc = self.song / 'lyrics.lrc'; lrc.write_text('[00:01.00]短句\n[00:05.00]下一句\n')
        stamp = P._lrc_stamp(self.song)
        lrc.write_text('[00:01.00]修改文字並加長很多仍然是同一句\n[00:05.00]換詞\n')
        self.assertEqual(P._lrc_stamp(self.song), stamp)
        lrc.write_text('[00:01.10]修改文字並加長很多仍然是同一句\n[00:05.00]換詞\n')
        self.assertNotEqual(P._lrc_stamp(self.song), stamp)

    def test_real_opencc_keeps_wording_traditional_lines_and_japanese(self):
        self.assertEqual(P.to_taiwan('我打开窗口收到信息等你回来'), '我打開窗口收到信息等你回來')
        original = '擠回路邊，打開窗口\n君の声が聞こえる'
        self.assertEqual(P.to_taiwan(original), original)
        self.assertEqual(P.fix_hui_text('擠迴路邊 輪迴 巡迴 迴轉'), '擠回路邊 輪迴 巡迴 迴轉')

    def test_hui_library_fix_preserves_manual_and_provider_lyrics_and_backs_up_automatic_text(self):
        auto = self.song / 'lyrics.lrc'; original = '[00:01.00]擠迴路邊\r\n[00:04.00]輪迴\r\n'.encode()
        auto.write_bytes(original); P.update_meta(self.song, lyrics_source='online')
        protected = []
        for i, source in enumerate(['import', 'manual', 'claude', 'gemini', 'openai', 'forced_alignment']):
            d = self.make_song(f'custom{i}', lyrics_source=source)
            for name in ['lyrics.lrc', 'lyrics_auto.lrc']:
                f = d / name; f.write_bytes(original); protected.append(f)
        web.fix_hui_library()
        self.assertIn('擠回路邊'.encode(), auto.read_bytes())
        self.assertIn(b'\r\n', auto.read_bytes())
        self.assertEqual(auto.with_name(auto.name + '.before-hui-fix.bak').read_bytes(), original)
        for f in protected: self.assertEqual(f.read_bytes(), original)
        self.assertTrue((self.root / '.hui_fixed').exists())

    def test_twp_repair_keeps_custom_active_versions_but_repairs_the_online_cache(self):
        old = '[00:01.00]我開啟視窗等你\n'; raw = '[00:01.00]我打开窗口等你\n'
        for source in ['import', 'manual', 'claude', 'gemini', 'openai', 'forced_alignment']:
            P.update_meta(self.song, lyrics_source=source)
            (self.song / 'lyrics.lrc').write_text('[00:02.00]我開啟視窗等你\n')
            online = self.song / 'lyrics_online.lrc'; online.write_text(old)
            (self.song / 'lyrics_candidates.json').write_text(json.dumps([dict(id='lrclib:1', synced=old)]))
            with patch.object(P, 'fetch_lyric_by_id', return_value=raw):
                self.assertGreater(P.twp_fix_song(self.song), 0)
            self.assertEqual((self.song / 'lyrics.lrc').read_text(), '[00:02.00]我開啟視窗等你\n')
            self.assertEqual(online.read_text(), '[00:01.00]我打開窗口等你\n')
            self.assertEqual(P.read_meta(self.song)['lyrics_source'], source)
        self.assertEqual(P.load_config()['openai_api_key'], 'fixture-key')

    def test_a_user_edit_during_online_lookup_wins_over_the_repair(self):
        P.update_meta(self.song, lyrics_source='online')
        lrc = self.song / 'lyrics.lrc'; old = '[00:01.00]我開啟視窗等你\n'; lrc.write_text(old)
        (self.song / 'lyrics_candidates.json').write_text(json.dumps([dict(id='lrclib:1', synced=old)]))
        def fetch(cand):
            lrc.write_text('[00:02.00]剛剛手動改的歌詞\n'); P.update_meta(self.song, lyrics_source='manual')
            return '[00:01.00]我打开窗口等你\n'
        with patch.object(P, 'fetch_lyric_by_id', side_effect=fetch):
            P.twp_fix_song(self.song)
        self.assertEqual(lrc.read_text(), '[00:02.00]剛剛手動改的歌詞\n')
        self.assertFalse(lrc.with_name(lrc.name + '.before-twp-fix.bak').exists())

    def test_idle_resume_survives_restart_and_respects_custom_work_cancel_and_streaming(self):
        playlist = self.make_song('play236')
        self.jobs.submit('playlist', playlist.name, Mock(), label='playlist:batch')
        stopped = self.make_song('stop236')
        cancel = self.jobs.submit('process', stopped.name, Mock(), label='pitch')
        self.jobs.state[cancel]['status'] = 'cancelled'
        self.make_song('done236', steps={'import': True, 'separate': True, 'pitch': True})
        self.make_song('dlbad01', dl_state='failed')
        self.make_song('dlstop1', dl_cancelled=True)
        tried = set(); self.assertEqual(web._unfinished_scan(tried), 1)
        snapshot = web._queue_snapshot(); self.assertEqual(snapshot, [{'song': 'song236', 'label': 'resume'}])
        del self.jobs.state[cancel]
        self.assertEqual(web._unfinished_scan(tried), 0)
        web.QUEUE_FILE.write_text(json.dumps(snapshot)); fresh = self.fresh_jobs()
        with patch.object(web, 'jobs', fresh):
            web.restore_queue(); self.assertEqual(web._queue_snapshot(), snapshot)
        fresh.paused = False
        self.assertIsNone(fresh._next(hold=True, slots=1)[0])
        restored_id = fresh.pending[0][0]
        self.assertEqual(fresh._next(hold=False, slots=1)[0], restored_id)

    def test_network_failure_is_retried_on_the_next_legacy_migration_pass(self):
        (self.song / 'lyrics_candidates.json').write_text('[]')
        with patch.object(web.time, 'sleep'), patch.object(P, 'live_status', return_value={'hold': False}), \
             patch.object(P, 'twp_fix_song', side_effect=OSError('offline')):
            web.twp_fix_library()
        self.assertFalse(json.loads((self.root / '.twp_fixed.json').read_text())['done'])
        with patch.object(web.time, 'sleep'), patch.object(P, 'live_status', return_value={'hold': False}), \
             patch.object(P, 'twp_fix_song', return_value=1):
            web.twp_fix_library()
        self.assertTrue(json.loads((self.root / '.twp_fixed.json').read_text())['done'])

    def test_explicit_priority_promotes_an_idle_resume_without_bypassing_global_pause(self):
        web._unfinished_scan(set())
        jid = self.jobs.pending[0][0]
        self.assertEqual(self.jobs.state[jid]['label'], 'resume')
        response = web.app.test_client().post('/api/songs/song236/prioritize', json={})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json['job'], jid)
        self.assertEqual(self.jobs.state[jid]['label'], 'separate,pitch')
        self.assertTrue(self.jobs.paused)
        self.assertIsNone(self.jobs._next(hold=True, slots=1)[0])
        self.jobs.paused = False
        self.assertEqual(self.jobs._next(hold=True, slots=1)[0], jid)

    def test_idle_recovery_waits_until_library_relocation_finishes(self):
        tried = set()
        with patch.dict(P.STORAGE, moving=True):
            self.assertEqual(web._unfinished_scan(tried), 0)
        self.assertEqual(self.jobs.pending, [])
        self.assertEqual(tried, set())


if __name__ == '__main__':
    unittest.main()
