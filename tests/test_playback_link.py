"""Exercise the public contract consumed by the uploaded LeihuLiveVocal 1.0.

The DLL is never executed: its bounded string scan is reproduced here.
"""
import unittest
from unittest.mock import patch
import app as web


def vst_singing(raw):
    key = raw.find(b'"playing"')
    colon = raw.find(b':', key) if key >= 0 else -1
    return colon >= 0 and b'true' in raw[colon + 1:colon + 17]


class PlaybackLinkTests(unittest.TestCase):
    def setUp(self):
        self.client = web.app.test_client()
        self.saved = dict(web.OVERLAY)
        self.owner = web._ov_owner
        self.clients = dict(web._ov_clients)
        web.OVERLAY.update(sid=None, playing=False, at=0, t=0, duration=0)
        web._ov_owner = None
        web._ov_clients.clear()
        self.clock = patch.object(web.time, 'time', return_value=100)
        self.now = self.clock.start()
        self.addCleanup(self.clock.stop)
        self.addCleanup(self.restore)

    def restore(self):
        web.OVERLAY.clear(); web.OVERLAY.update(self.saved)
        web._ov_owner = self.owner
        web._ov_clients.clear(); web._ov_clients.update(self.clients)

    def post(self, client='practice', seq=1, playing=True, **fields):
        data = dict(client=client, seq=seq, sid='song', t=3, duration=60, playing=playing, color=True)
        data.update(fields)
        return self.client.post('/api/overlay', json=data)

    def state(self):
        r = self.client.get('/api/overlay')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers['Cache-Control'], 'no-store')
        self.assertEqual(vst_singing(r.data[:65536]), r.json['playing'])
        return r.json

    def test_practice_play_pause_and_end_drive_talk_sing_not_other_true_fields(self):
        self.assertFalse(self.state()['playing'])
        self.post(); self.assertTrue(self.state()['playing'])
        self.post(seq=2, playing=False, title='true', lines=[dict(text='"playing":true')])
        self.assertFalse(self.state()['playing'])
        self.post(seq=3, t=59)
        self.now.return_value=102
        self.assertFalse(self.state()['playing'])
        self.assertEqual(self.state()['t'], 60)

    def test_large_lyrics_and_embedded_playing_text_cannot_hide_or_spoof_flag(self):
        for playing in [False, True]:
            self.post(seq=1+int(playing), playing=playing, lines=[dict(text='"playing":true'+'歌'*40000)])
            self.assertEqual(self.state()['playing'], playing)

    def test_idle_background_window_cannot_clobber_practice_or_paused_lyrics(self):
        self.post()
        self.post(client='bgm', playing=False, sid=None)
        self.assertTrue(self.state()['playing'])
        self.post(seq=2, playing=False)
        self.post(client='bgm', seq=2, playing=False, sid=None)
        self.assertFalse(self.state()['playing'])
        self.assertEqual(self.state()['sid'], 'song')

    def test_delayed_packets_close_and_stale_heartbeats_do_not_latch_sing(self):
        self.post(seq=3, playing=False)
        self.post(seq=2)
        self.assertFalse(self.state()['playing'])
        self.post(seq=4)
        self.post(client='bgm', close=True)
        self.assertTrue(self.state()['playing'])
        self.post(seq=5, close=True)
        self.assertFalse(self.state()['playing'])
        self.post(seq=6)
        self.now.return_value=113
        self.assertFalse(self.state()['playing'])
        self.post(client='next', playing=False, sid=None)
        self.assertIsNone(self.state()['sid'])

    def test_legacy_api_and_lyrics_version_parameter_remain_compatible(self):
        self.client.post('/api/overlay', json=dict(sid='legacy', playing=True, lines=[dict(text='line')]))
        s=self.state();self.assertTrue(s['playing']);self.assertEqual(s['lines'],[dict(text='line')])
        self.assertNotIn('lines',self.client.get('/api/overlay?ver='+str(s['ver'])).json)
