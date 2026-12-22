import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from flask import Flask,jsonify
import background_music as B
import pipeline as P

class BackgroundMusicTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.music=self.root/'music';self.music.mkdir()
        self.manager=B.BackgroundMusic(self.root)
        app=Flask(__name__)
        app.register_error_handler(P.UserError,lambda e:(jsonify(error=str(e)),400))
        B.register(app,self.manager);self.client=app.test_client()
    def save(self,**kw):
        return self.client.post('/api/background-music',json=dict(enabled=True,folder=str(self.music),volume=.3,**kw))
    def beat(self,name,seq=1,busy=False,**kw):
        return self.client.post('/api/background-music/session',json=dict(session=name,seq=seq,busy=busy,**kw)).json
    def test_initial_state_is_disabled_without_creating_files_and_default_folder_is_created_on_enable(self):
        s=self.client.get('/api/background-music').json
        self.assertFalse(s['enabled']);self.assertEqual(s['tracks'],[]);self.assertFalse((self.root/'background-music').exists())
        r=self.client.post('/api/background-music',json=dict(enabled=True,folder=s['folder'],volume=.2))
        self.assertEqual(r.status_code,200);self.assertTrue((self.root/'background-music').is_dir())
        self.assertEqual(B.BackgroundMusic(self.root).settings()['volume'],.2)
    def test_scan_includes_supported_nested_files_in_stable_order_and_streams_ranges(self):
        (self.music/'子資料夾').mkdir();(self.music/'02.WAV').write_bytes(b'abcdefghijklmnop')
        (self.music/'01.mp3').write_bytes(b'music');(self.music/'子資料夾/03.flac').write_bytes(b'flac')
        (self.music/'private.txt').write_text('not audio')
        r=self.save();self.assertEqual(r.status_code,200,r.json)
        tracks=r.json['tracks'];self.assertEqual([t['name'] for t in tracks],['01.mp3','02.WAV','子資料夾/03.flac'])
        data=self.client.get(tracks[1]['url'],headers={'Range':'bytes=2-5'})
        self.assertEqual(data.status_code,206);self.assertEqual(data.data,b'cdef');data.close()
    def test_invalid_settings_do_not_replace_previous_settings_or_other_app_data(self):
        self.save();before=self.manager.file.read_bytes();config=self.root/'config.json';config.write_text('{"key":"fixture"}')
        for patching in [dict(enabled='yes'),dict(volume=True),dict(volume=1.1),dict(volume=float('nan')),dict(folder='../music'),dict(folder=str(self.root/'missing'))]:
            body=dict(enabled=True,folder=str(self.music),volume=.2);body.update(patching)
            r=self.client.post('/api/background-music',json=body);self.assertEqual(r.status_code,400,r.json)
            self.assertEqual(self.manager.file.read_bytes(),before)
        self.assertEqual(config.read_text(),'{"key":"fixture"}')
    def test_media_cannot_escape_the_selected_folder_or_keep_using_an_old_folder(self):
        outside=self.root/'outside.wav';outside.write_bytes(b'private')
        (self.music/'link.wav').symlink_to(outside);(self.music/'own.wav').write_bytes(b'audio')
        tracks=self.save().json['tracks'];self.assertEqual([t['name'] for t in tracks],['own.wav'])
        self.assertEqual(self.client.get('/api/background-music/audio/../../outside.wav').status_code,404)
        another=self.root/'another';another.mkdir()
        self.manager.save(dict(folder=str(another),enabled=True,volume=.2))
        self.assertEqual(self.client.get(tracks[0]['url']).status_code,404)
    def test_file_replaced_with_an_external_symlink_is_not_served(self):
        f=self.music/'own.wav';f.write_bytes(b'audio');track=self.save().json['tracks'][0]
        f.unlink();outside=self.root/'private.wav';outside.write_bytes(b'private');f.symlink_to(outside)
        self.assertEqual(self.client.get(track['url']).status_code,404)
    def test_only_one_window_can_play_and_any_practice_window_pauses_all_background_music(self):
        self.save();self.assertTrue(self.beat('desktop')['allowed']);self.assertFalse(self.beat('shared')['allowed'])
        self.assertTrue(self.beat('shared',2,True)['busy']);self.assertFalse(self.beat('desktop',2)['allowed'])
        self.beat('shared',3,False);self.assertTrue(self.beat('desktop',3)['allowed'])
    def test_delayed_idle_reports_cannot_override_a_newer_busy_report(self):
        self.save();self.beat('desktop',1);self.beat('desktop',3,True)
        self.assertTrue(self.beat('desktop',2,False)['busy'])
        self.assertTrue(self.beat('shared',1)['busy']);self.beat('desktop',4,False)
        self.assertTrue(self.beat('desktop',5)['allowed'])
    def test_closed_or_expired_windows_release_ownership_and_do_not_hold_practice_forever(self):
        self.save()
        with patch.object(B.time,'monotonic',return_value=10):self.beat('desktop');self.beat('shared')
        with patch.object(B.time,'monotonic',return_value=12):
            self.beat('desktop',2,close=True);self.assertTrue(self.beat('shared',2)['allowed'])
            self.beat('desktop',3,True)
        with patch.object(B.time,'monotonic',return_value=18):self.assertTrue(self.beat('shared',3)['allowed'])
    def test_turning_off_music_revokes_existing_ownership(self):
        self.save();self.assertTrue(self.beat('desktop')['allowed'])
        self.manager.save(dict(enabled=False))
        self.assertFalse(self.beat('desktop',2)['allowed'])
