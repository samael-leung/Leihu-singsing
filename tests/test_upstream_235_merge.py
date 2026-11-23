"""New model recovery/UI state must preserve custom imports and useful errors."""
import hashlib
import logging
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import app as web
import gpu_worker as G
import pipeline as P


class Upstream235Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root = Path(temp.name); self.lib = self.root / 'library'; self.lib.mkdir()
        self.models = self.root / 'models'; (self.models / 'uvr').mkdir(parents=True)
        for name, value in [('LIB', self.lib), ('MODELS', self.models), ('CONFIG_PATH', self.root / 'config.json')]:
            p = patch.object(P, name, value); p.start(); self.addCleanup(p.stop)
        P.save_config(dict(P.DEFAULT_CONFIG, ai_mode='api', api_provider='openai', openai_api_key='fixture-secret'))
        with patch.object(P.threading, 'Thread'):
            self.jobs = P.Jobs()
        for name, value in [('jobs', self.jobs), ('UI_PREFS', self.root / 'ui_prefs.json')]:
            p = patch.object(web, name, value); p.start(); self.addCleanup(p.stop)
        self.song = self.lib / 'song235'; self.song.mkdir()
        P.write_meta(self.song, dict(id='song235', title='測試', steps={'import': True}, notes=[]))
        self.client = web.app.test_client()

    def test_server_volume_preferences_persist_zero_values_and_exclude_unrelated_keys(self):
        data = {'masterVol': 0, 'micGain': 1.5, 'lastVol': {'lead': .2}, 'openai_api_key': 'do-not-store'}
        self.assertEqual(self.client.post('/api/ui-prefs', json=data).status_code, 200)
        self.assertEqual(self.client.get('/api/ui-prefs').json, {k: data[k] for k in web.UI_PREF_KEYS})
        self.assertEqual(P.load_config()['openai_api_key'], 'fixture-secret')

    def test_upgrade_waits_for_custom_playlist_and_repairs_unfinished_songs(self):
        self.jobs.submit('playlist', 'song235', Mock(), label='playlist:batch')
        d = self.lib / 'broken01'; d.mkdir()
        P.write_meta(d, dict(id='broken01', title='未完成', steps={'import': True}, notes=[]))
        with patch.object(P, 'hqv_ready', return_value=True), patch.object(P, 'vocal_model', return_value=P.HQ_VOCAL):
            result = self.client.post('/api/upgrade-separation', json={})
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json, {'queued': 1, 'unfinished': 1})
        self.assertEqual([(j['kind'], j['song']) for j in self.jobs.state.values()],
                         [('playlist', 'song235'), ('process', 'broken01')])

    def test_unfinished_job_finds_lyrics_only_if_the_song_has_no_existing_lyrics(self):
        for source in [None, 'manual', 'openai', 'forced_alignment']:
            self.jobs.pending.clear(); self.jobs.state.clear()
            P.update_meta(self.song, lyrics_source=source)
            with patch.object(P, 'process_song', return_value=Mock()), \
                 patch.object(P, 'search_lyrics_later') as search, patch.object(web, 'prerender_key'):
                web.submit_unfinished('song235', ['separate', 'pitch'])
                self.jobs.pending[0][1](Mock())
                self.assertEqual(search.call_count, int(source is None))
                if source is None: self.assertTrue(search.call_args.kwargs['apply_first'])

    def test_system_exit_model_error_becomes_readable_and_logger_is_cleaned(self):
        class Separator:
            def __init__(self, **kwargs): pass
            def load_model(self, **kwargs):
                logging.getLogger('audio_separator').error('Error: fixture model is damaged')
                raise SystemExit(1)
        fake = types.ModuleType('audio_separator.separator'); fake.Separator = Separator
        logger = logging.getLogger('audio_separator'); handlers = list(logger.handlers)
        with patch.dict(sys.modules, {'audio_separator': types.ModuleType('audio_separator'),
                                     'audio_separator.separator': fake, 'torch': types.ModuleType('torch')}):
            with self.assertRaisesRegex(RuntimeError, 'fixture model is damaged'):
                G.t_separate(P, Mock(), 'model.ckpt', 'mix.wav', str(self.root), 2, False, 'test', 0, 1)
        self.assertEqual(logger.handlers, handlers)

    def test_corrupt_model_is_removed_and_valid_model_is_kept(self):
        good = b'valid model'; sha = hashlib.sha256(good).hexdigest()
        path = self.models / 'uvr' / 'test.ckpt'; path.write_bytes(b'bad')
        yaml = self.models / 'uvr' / 'test.yaml'; yaml.write_bytes(b'<html>wrong download</html>')
        specs = {'test.ckpt': (len(good), sha, []), 'test.yaml': (None, None, [])}
        with patch.object(P, 'MODEL_FILES', specs), patch.object(P, '_MODEL_CHECKED', set()):
            P._check_model_file('test.ckpt')
        self.assertFalse(path.exists()); self.assertFalse(yaml.exists())
        path.write_bytes(good)
        with patch.object(P, 'MODEL_FILES', specs), patch.object(P, '_MODEL_CHECKED', set()):
            P._check_model_file('test.ckpt')
        self.assertEqual(path.read_bytes(), good)

    def test_model_fallback_reason_survives_the_final_separation_status_update(self):
        def fallback(d, cfg, report):
            P._hq_fail_note(d, '人聲', RuntimeError('fixture incompatible model'))
        with patch.object(P, 'module_status', return_value={'uvr': True}), \
             patch.object(P, 'separate_uvr', side_effect=fallback), patch.object(P, 'is_acapella', return_value=False):
            P.step_separate(self.song, P.DEFAULT_CONFIG, Mock())
        self.assertTrue(any('fixture incompatible model' in note for note in P.read_meta(self.song)['notes']))


if __name__ == '__main__':
    unittest.main()
