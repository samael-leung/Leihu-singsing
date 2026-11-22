"""Restart recovery, local readings, onset placement and collision-safe exports."""
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np
import soundfile as sf
import app as web
import pipeline as P
import share as SH


class Upstream233Tests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(); self.addCleanup(folder.cleanup)
        self.root = Path(folder.name); self.lib = self.root / 'library'; self.lib.mkdir()
        for name, value in [('LIB', self.lib), ('CONFIG_PATH', self.root / 'config.json')]:
            change = patch.object(P, name, value); change.start(); self.addCleanup(change.stop)
        P.save_config(dict(P.DEFAULT_CONFIG, queue_paused=True, ai_mode='api', api_provider='openai',
                           openai_api_key='fixture-private-key', parallel_separation=True))
        self.jobs = self.fresh_jobs()
        for name, value in [('jobs', self.jobs), ('QUEUE_FILE', self.root / 'queue.json'),
                            ('_QUEUE_READY', threading.Event())]:
            change = patch.object(web, name, value); change.start(); self.addCleanup(change.stop)
        self.song = self.make_song('song233')
        self.client = web.app.test_client()

    def fresh_jobs(self):
        with patch.object(P.threading, 'Thread'):
            return P.Jobs(live_safe=True, pipeline=True)

    def make_song(self, sid):
        d = self.lib / sid; d.mkdir()
        P.write_meta(d, dict(id=sid, title='Dr. Song', steps={'pitch': True}, notes=[], fine_queued=False))
        (d / 'lyrics.lrc').write_text('[00:01.00]明日へ\n[00:04.00]明日へ\n')
        return d

    def test_queue_round_trip_preserves_order_pause_and_custom_settings(self):
        labels = ['all', 'fine', 'max', 'upgrade', 'separate,pitch', 'lyrics']
        for i, label in enumerate(labels):
            sid = f'song{i:03d}'; self.make_song(sid)
            self.jobs.submit('process', sid, Mock(), label=label)
        jid, _ = self.jobs.pending.pop(0)
        self.jobs.state[jid]['status'] = 'running'; self.jobs.running[jid] = 'gpu'
        # Playlist/YouTube jobs have their own durable recovery; exports are user-triggered.
        for kind, label in [('playlist', 'playlist:batch'), ('process', 'youtube'), ('export', 'take')]:
            self.jobs.submit(kind, 'song233', Mock(), label=label)
        canceled = self.jobs.submit('process', 'song233', Mock(), label='pitch')
        self.jobs.state[canceled]['cancel'] = True
        snapshot = web._queue_snapshot()
        self.assertEqual([s['label'] for s in snapshot], labels)
        P.atomic_write_text(web.QUEUE_FILE, json.dumps(snapshot))
        fresh = self.fresh_jobs()
        with patch.object(web, 'jobs', fresh), patch.object(P, 'hq_ready', return_value=True):
            web.restore_queue(); web.restore_queue()  # idempotent while work is still queued
            self.assertEqual(web._queue_snapshot(), snapshot)
        self.assertTrue(web._QUEUE_READY.is_set()); self.assertTrue(fresh.paused)
        self.assertEqual(P.load_config()['openai_api_key'], 'fixture-private-key')
        self.assertTrue(P.load_config()['parallel_separation'])

    def test_stale_fine_mark_is_cleared_without_reprocessing_songs(self):
        P.update_meta(self.song, fine_queued=True, fine_suggest=True)
        original = (self.song / 'lyrics.lrc').read_bytes()
        web.restore_queue()
        meta = P.read_meta(self.song)
        self.assertFalse(meta['fine_queued']); self.assertTrue(meta['fine_suggest'])
        self.assertEqual(self.jobs.pending, [])
        self.assertEqual((self.song / 'lyrics.lrc').read_bytes(), original)

    def test_restored_full_import_uses_the_mix_after_the_original_was_removed(self):
        audio = np.zeros((P.SR, 2), dtype=np.float32)
        sf.write(self.song / 'original.wav', audio, P.SR)
        P.step_import(self.song, Mock())
        self.assertFalse(list(self.song.glob('original.*')))
        mix = P.stem_path(self.song, 'mix'); before = mix.read_bytes()
        web.QUEUE_FILE.write_text(json.dumps([{'song': 'song233', 'label': 'all'}]))
        web.restore_queue()
        with patch.object(P, 'step_separate') as separate, patch.object(P, 'step_pitch') as pitch, \
             patch.object(P, 'measure_stem_loudness'), patch.object(P, 'live_light_cfg', return_value=None), \
             patch.object(P, 'search_lyrics_later'):
            self.jobs.pending[0][1](Mock())
        separate.assert_called_once(); pitch.assert_called_once()
        self.assertEqual(mix.read_bytes(), before)
        self.assertTrue(P.read_meta(self.song)['steps']['import'])

    def test_import_recovery_finishes_metadata_when_only_the_mix_was_saved(self):
        sf.write(P.stem_path(self.song, 'mix'), np.zeros((P.SR, 2), dtype=np.float32), P.SR)
        P.update_meta(self.song, steps={})
        P.step_import(self.song, Mock())
        meta = P.read_meta(self.song)
        self.assertTrue(meta['steps']['import'])
        self.assertEqual(meta['duration'], 1)

    def test_bad_queue_document_and_unknown_labels_do_not_create_jobs(self):
        for content in ['{bad json', '{}', '[{"song":"song233","label":"unknown"}]']:
            web.QUEUE_FILE.write_text(content)
            web.restore_queue()
            self.assertEqual(self.jobs.pending, [])
            self.assertTrue(web._QUEUE_READY.is_set())

    def test_fine_job_keeps_mark_when_deferred_and_clears_it_on_failure_or_cancel(self):
        for error, marked in [(P.JobDeferred('paused'), True), (P.JobCancelled('stopped'), False),
                              (RuntimeError('model failed'), False)]:
            with self.subTest(error=type(error).__name__):
                self.jobs = self.fresh_jobs()
                with patch.object(web, 'jobs', self.jobs), patch.object(P, 'fine_job', return_value=Mock(side_effect=error)):
                    web.queue_fine('song233')
                    with self.assertRaises(type(error)):
                        self.jobs.pending[0][1](Mock())
                self.assertEqual(P.read_meta(self.song)['fine_queued'], marked)

    def test_song_list_only_marks_fine_work_that_is_actually_queued(self):
        P.update_meta(self.song, fine_queued=True)
        self.assertFalse(self.client.get('/api/songs').json[0]['fine_queued'])
        web.queue_fine('song233')
        self.assertTrue(self.client.get('/api/songs').json[0]['fine_queued'])

    def test_local_and_global_kana_overrides_coexist_and_survive_reload(self):
        key = '明日へ␟1␟0'
        base = '/api/songs/song233/kana'
        self.assertEqual(self.client.post(base, json={'base': '明日', 'reading': 'あした'}).status_code, 200)
        result = self.client.post(base, json={'at': key, 'base': '明日', 'reading': 'あす'})
        self.assertEqual(result.json['kana_fix'], {'明日': 'あした'})
        self.assertEqual(result.json['kana_at'], {key: 'あす'})
        self.assertEqual(self.client.get('/api/songs/song233/lyrics').json['kana_at'], {key: 'あす'})
        result = self.client.post(base, json={'base': '明日', 'reading': 'みょうにち', 'clear_keys': [key]})
        self.assertEqual(result.json['kana_at'], {})
        self.assertEqual(P.read_meta(self.song)['kana_fix'], {'明日': 'みょうにち'})
        self.assertEqual(P.load_config()['openai_api_key'], 'fixture-private-key')

    def test_unique_paths_preserve_files_directories_and_dotted_sidecar_bases(self):
        p = self.root / 'Dr. Song.lrc'; p.write_text('original')
        (self.root / 'Dr. Song (2).lrc').write_text('second')
        self.assertEqual(P.unique_path(p).name, 'Dr. Song (3).lrc')
        self.assertEqual(p.read_text(), 'original')
        folder = self.root / 'Dr. Song'; folder.mkdir()
        self.assertEqual(P.unique_path(folder).name, 'Dr. Song (2)')
        base = self.root / 'Dr. Song_我的演唱_take233'
        base.with_name(base.name + '.wav').touch()
        base.with_name(base.name + ' (2)_成績卡.png').touch()
        self.assertEqual(P.unique_path(base, ('.wav', '.mp4', '_成績卡.png')).name, base.name + ' (3)')

    def test_repeated_lyrics_exports_do_not_overwrite_previous_content(self):
        with patch.object(P, 'downloads_dir', return_value=self.root / 'exports'):
            first = self.client.post('/api/songs/song233/lyrics/export', json={'format': 'lrc'})
            self.assertEqual(first.status_code, 200, first.text)
            original = Path(first.json['path']).read_bytes()
            second = self.client.post('/api/songs/song233/lyrics/export', json={'format': 'lrc'})
        self.assertNotEqual(first.json['path'], second.json['path'])
        self.assertEqual(Path(first.json['path']).read_bytes(), original)

    def test_take_export_uses_one_number_for_all_formats_with_dotted_titles(self):
        takes = self.song / 'takes'; takes.mkdir(); tid = 'take233'
        (takes / f'{tid}.json').write_text(json.dumps({'status': 'done', 'acc': 1, 'frames': 500})); (takes / f'{tid}.wav').touch()
        folder = self.root / 'exports' / P.APP_NAME; folder.mkdir(parents=True)
        stem = 'Dr. Song_我的演唱_take233'
        original = folder / f'{stem}.wav'; original.write_bytes(b'old export')
        (folder / f'{stem} (2)_成績卡.png').write_bytes(b'old scorecard')
        def output(*args):
            p = args[-1]; p.write_bytes(b'new export'); return p
        with patch.object(P, 'downloads_dir', return_value=self.root / 'exports'), \
             patch.object(web, '_need_variant', return_value=None), \
             patch.object(SH, 'mix_take', return_value=(np.zeros((2, 100)), P.SR, {})), \
             patch.object(SH, 'export_audio', side_effect=output), patch.object(SH, 'export_scorecard', side_effect=output):
            result = self.client.post(f'/api/songs/song233/takes/{tid}/export', json={'formats': ['wav', 'mp3', 'png']})
            self.assertEqual(result.status_code, 200, result.text)
            self.jobs.pending[0][1](Mock())
        self.assertEqual(original.read_bytes(), b'old export')
        for path in result.json['files']:
            self.assertIn(stem + ' (3)', path)
            self.assertEqual(Path(path).read_bytes(), b'new export')

    def test_onset_alignment_finds_known_offset_and_rejects_silence(self):
        rng = np.random.default_rng(233)
        amplitude = np.zeros(1600, dtype=np.float32)
        for start in rng.choice(np.arange(100, 1400), 35, replace=False):
            amplitude[start:start + 6] = rng.uniform(.1, .9)
        ref = np.repeat(amplitude, 160)
        (self.song / 'lead.flac').touch()
        mine = ref[63 * 160:1263 * 160]
        with patch.object(P, 'read_audio', return_value=ref):
            self.assertAlmostEqual(P.onset_offset(self.song, mine, .5, 1), .13, places=2)
            self.assertIsNone(P.onset_offset(self.song, np.zeros_like(mine), .5, 1))

    def test_recording_placement_changes_without_changing_score_and_invalidates_cache(self):
        takes = self.song / 'takes'; takes.mkdir(); tid = 'take233'
        info = takes / f'{tid}.json'; info.write_text(json.dumps({'start': 1, 'key': 0, 'speed': 1}))
        pitch = np.full(500, 60, dtype=np.float32)
        with patch.object(P, 'read_audio', return_value=np.ones(16000, dtype=np.float32)), \
             patch.object(P, 'track_pitch', return_value=pitch), \
             patch.object(P, 'load_pitch', return_value=(np.full(2000, 60, dtype=np.float32), None)), \
             patch.object(P, 'onset_offset', return_value=None):
            P.score_take(self.song, tid, Mock())
            previous = json.loads(info.read_text())
            for name in [f'{tid}.preview.wav', f'{tid}.vocal_test.wav']:
                (takes / name).touch()
            with patch.object(P, 'onset_offset', return_value=.13):
                P.score_take(self.song, tid, Mock())
        current = json.loads(info.read_text())
        self.assertEqual(current['acc'], previous['acc'])
        self.assertEqual(current['score_offset'], previous['score_offset'])
        self.assertEqual(current['offset'], .13)
        self.assertEqual(current['pitch']['t0'], 1.13)
        self.assertEqual(current['algo'], 5)
        self.assertFalse(list(takes.glob(f'{tid}.*.wav')))


if __name__ == '__main__':
    unittest.main()
