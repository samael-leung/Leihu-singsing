"""New upstream audio/alignment behavior and preserved legacy controls."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
import soundfile as sf
import app as web
import pipeline as P
import mms_align as M


class Upstream245Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.d=Path(t.name)

    def test_alignment_listens_to_both_vocal_stems_without_processing_a_model(self):
        sf.write(self.d/'lead.wav',np.full(1600,.02,dtype=np.float32),16000,subtype='FLOAT')
        sf.write(self.d/'back.wav',np.full(1600,.03,dtype=np.float32),16000,subtype='FLOAT')
        np.testing.assert_allclose(M.load_vocal(self.d),.05,atol=1e-7)
        self.assertLess(M.silent_level(np.full(100,.001)),.001)
        self.assertEqual(M.silent_level(np.ones(100)),.004)

    def test_alignment_windows_respect_reference_and_reject_impossible_order(self):
        em=np.log(np.full((7,3),.01));em[0:2,1]=np.log(.95);em[4:6,2]=np.log(.95);em[[2,3,6],0]=np.log(.95)
        out=M.viterbi(em,[1,2],np.array([0,4]),np.array([2,6]))
        self.assertEqual([(a,b) for a,b,_ in out],[(0,2),(4,6)])
        self.assertIsNone(M.viterbi(em,[1,2],np.array([4,0]),np.array([6,2])))
        self.assertTrue(M.is_credit('混音師：測試'))
        self.assertFalse(M.is_credit('這是要唱的句子'))

    def test_online_timing_hints_skip_credit_and_keep_repeated_line_order(self):
        (self.d/'lyrics_online.lrc').write_text('[00:01.00]春天\n[00:04.00]來了\n[00:10.00]春天\n')
        hints=P.align_hints(self.d,['春天','來了','春天'])
        self.assertEqual(hints,{0:1,1:4,2:10})

    def test_legacy_timing_window_and_all_lyric_controls_remain_available(self):
        c=web.app.test_client()
        with c.get('/timing?owner=test') as response:self.assertEqual(response.status_code,200)
        with c.get('/') as response:text=response.data.decode()
        for id in ['lyr-lang','lyr-redo','lyr-rp','lyr-group','lyr-redo-max','timing-box','timing-pop','lv-pop','ref-lyrics','align-local','align-done']:
            self.assertEqual(text.count('id="'+id+'"'),1,id)
        self.assertEqual(c.get('/api/ping').json,{'ok':True})
