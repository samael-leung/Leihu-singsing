"""Exercise upstream 2.5.0 local protocols without external services or models."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import app as web
import pipeline as P

class Upstream250Tests(unittest.TestCase):
    def setUp(self):
        self.client=web.app.test_client()
        saved=copy.deepcopy(web.TIMING)
        self.addCleanup(lambda:(web.TIMING.clear(),web.TIMING.update(saved)))
        web.TIMING.update(state={},sseq=0,cmds=[],cseq=0,seen={})

    def test_timing_states_and_commands_stay_with_their_window(self):
        self.assertEqual(self.client.post('/api/timing/state',json={'owner':'first','lines':[[1,'測試']],'t':2}).status_code,200)
        self.client.post('/api/timing/state',json={'owner':'second','t':8})
        first=self.client.get('/api/timing/state?owner=first&after=0').json
        self.assertEqual(first['t'],2)
        self.client.post('/api/timing/cmd',json={'owner':'first','cmd':{'a':'seekrel','d':2}})
        self.client.post('/api/timing/cmd',json={'owner':'second','cmd':{'a':'toggle'}})
        self.assertEqual(self.client.get('/api/timing/cmds?owner=first&after=0').json['cmds'],[{'a':'seekrel','d':2}])
        self.assertEqual(self.client.get('/api/timing/cmds?owner=second&after=0').json['cmds'],[{'a':'toggle'}])

    def test_duet_obs_stream_counts_viewers_delivers_data_and_releases_on_close(self):
        saved=copy.deepcopy(web.DUET_LIVE)
        self.addCleanup(lambda:(web.DUET_LIVE.clear(),web.DUET_LIVE.update(saved)))
        web.DUET_LIVE.update(q=[],seq=0,n=0)
        self.assertEqual(self.client.post('/api/duet/live',data=b'ignored').json['n'],0)
        response=self.client.get('/api/duet/live/stream',buffered=False)
        self.addCleanup(response.close)
        self.assertEqual(response.headers['Cache-Control'],'no-store')
        self.assertEqual(next(response.response)[:4],b'2TDL')
        self.assertEqual(self.client.post('/api/duet/live',data=b'fixture-packet').json['n'],1)
        self.assertEqual(next(response.response),b'fixture-packet')
        response.close()
        self.assertEqual(web.DUET_LIVE['n'],0)
        self.assertEqual(web.DUET_LIVE['q'],[])

    def test_usage_write_failure_keeps_the_already_obtained_ai_result(self):
        import claude_api as A
        with patch.object(A,'_load',return_value={'calls':[]}), patch.object(P,'atomic_write_text',side_effect=OSError('read-only')),patch.object(P,'log_error') as log:
            result=A.record('fixture',type('Usage',(),{'input_tokens':1,'output_tokens':1})(),'fixture','fixture')
            log.assert_called_once()
            self.assertEqual(result['song'],'fixture')

    def test_new_pages_and_scripts_are_packaged_and_served(self):
        for url in ['/timing','/duet-live','/static/duet.js','/static/duet-worker.js','/static/duet-worklet.js']:
            with self.client.get(url) as response:self.assertEqual(response.status_code,200,url)
        with self.client.get('/') as response:html=response.data.decode()
        self.assertEqual(html.count('id="lv-pop"'),1)
        self.assertIn('/static/duet.js',html)
