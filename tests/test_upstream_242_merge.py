"""Precise word alignment keeps provider choice, original modes and manual edits."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
import numpy as np
import app as web
import pipeline as P
import ai_api as A

class Upstream242Tests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        self.root=Path(temp.name);self.lib=self.root/'library';self.lib.mkdir()
        for obj,name,value in [(P,'LIB',self.lib),(P,'CONFIG_PATH',self.root/'config.json'),(A,'USAGE_PATH',self.root/'usage.json')]:
            p=patch.object(obj,name,value);p.start();self.addCleanup(p.stop)
        P.save_config(dict(P.DEFAULT_CONFIG,ai_mode='api',api_provider='openai',ai_setup_complete=True,openai_api_key='fixture',anthropic_api_key='fixture',gemini_api_key='fixture',queue_paused=True))
        with patch.object(P.threading,'Thread'): jobs=P.Jobs(live_safe=True,pipeline=True)
        p=patch.object(web,'jobs',jobs);p.start();self.addCleanup(p.stop);self.jobs=jobs
        self.song=self.lib/'song242';self.song.mkdir();self.client=web.app.test_client()
        P.write_meta(self.song,dict(id='song242',title='測試',duration=30,steps={'import':True,'separate':True,'pitch':True},lyrics_source='manual',notes=[]))
        (self.song/'lyrics.lrc').write_text('[00:01.00]原歌詞\n');(self.song/'lead.flac').touch()
        self.words=[(1+i*.3,1.3+i*.3,c) for i,c in enumerate('春天來了春天來了')]
        (self.song/P.WORDS_FILE).write_text(json.dumps(self.words,ensure_ascii=False))
        (self.song/'lyrics_auto.lrc').write_text('[00:01.00]春天來了\n[00:02.20]春天來了\n')
        p=patch.object(P,'_onsets',return_value=(np.array([]),np.array([])));p.start();self.addCleanup(p.stop)

    def test_repeated_verses_keep_order_traditional_text_and_precise_word_times(self):
        out,ratio=P.align_lines_to_words(['春天來了','春天來了'],self.song)
        self.assertEqual(ratio,1);self.assertEqual([x['t'] for x in out],[1,2.2])
        self.assertEqual([x['text'] for x in out],['春天來了','春天來了'])
        lrc=P.lines_to_lrc(out);self.assertIn('<00:01.60>來',lrc);self.assertIn('<00:02.80>來',lrc)
        self.assertTrue(all(a[1]<b[1] for row in out for a,b in zip(row['chars'],row['chars'][1:])))

    def test_low_confidence_lines_do_not_export_guessed_character_times(self):
        out,ratio=P.align_lines_to_words(['春天來了','完全不同的新句子'],self.song,words=self.words[:4])
        self.assertLess(ratio,.7);self.assertEqual(out[1]['chars'],[])
        self.assertIn('完全不同的新句子',P.lines_to_lrc(out))

    def test_word_cache_does_not_retranscribe_or_replace_current_lyrics(self):
        original=(self.song/'lyrics.lrc').read_bytes()
        with patch('gpu_worker.call') as call:
            P.ensure_words(self.song,P.load_config(),Mock());call.assert_not_called()
        self.assertEqual((self.song/'lyrics.lrc').read_bytes(),original)
        P.local_align_job('song242',['春天來了','春天來了'],method='words')(Mock())
        self.assertEqual(P.read_meta(self.song)['lyrics_source'],'aligned')
        self.assertEqual(P.read_meta(self.song)['align_ratio'],1)

    def test_fresh_word_cache_uses_isolated_worker_and_keeps_manual_lyrics(self):
        (self.song/P.WORDS_FILE).unlink();old=(self.song/'lyrics.lrc').read_bytes()
        with patch.object(P,'analysis_vocal',return_value=np.zeros(160,dtype=np.float32)), \
             patch('gpu_worker.call',return_value={'words':[dict(start=1,end=1.3,word='春')]}) as call:
            P.ensure_words(self.song,P.load_config(),Mock())
            self.assertEqual(call.call_args.args[0],'whisper')
        self.assertEqual((self.song/'lyrics.lrc').read_bytes(),old)
        self.assertEqual(P.load_words(self.song),[(1.,1.3,'春')])

    def test_local_alignment_rejects_edits_during_queue_and_during_recognition(self):
        for when in ['queue','running','source']:
            P.update_meta(self.song,lyrics_source='manual');(self.song/'lyrics.lrc').write_text('original')
            run=P.local_align_job('song242',['春天來了'],method='words')
            def edit(*args):
                if when=='source': P.update_meta(self.song,lyrics_source='forced_alignment')
                else: (self.song/'lyrics.lrc').write_text('new user edit')
            if when=='queue':edit()
            with patch.object(P,'ensure_words',side_effect=edit):
                with self.assertRaisesRegex(P.UserError,'修改'):run(Mock())
            self.assertEqual((self.song/'lyrics.lrc').read_text(),'original' if when=='source' else 'new user edit')

    def test_new_alignment_result_is_requested_and_validated_for_every_provider(self):
        for active in ['ollama','openai','claude','gemini']:
            P.save_config(dict(P.load_config(),ai_mode='local' if active=='ollama' else 'api',api_provider=active))
            data={'matches':[1,2]};text=json.dumps(data)
            reply={'ollama':{'message':{'content':text},'done':True,'done_reason':'stop'},
                   'openai':{'choices':[{'message':{'content':text},'finish_reason':'stop'}]},
                   'claude':{'content':[{'type':'tool_use','name':'match_lines','input':data}],'stop_reason':'tool_use'},
                   'gemini':{'candidates':[{'content':{'parts':[{'text':text}]},'finishReason':'STOP'}]}}[active]
            with patch.object(A,'_request',return_value=reply) as send:
                result=self.client.post('/api/songs/song242/ai/align',json={'text':'春天來了\n春天來了'})
            self.assertEqual(result.status_code,200,(active,result.json));self.assertEqual(result.json['ratio'],1)
            self.assertEqual(P.read_meta(self.song)['lyrics_source'],active)
            body=send.call_args.args[1]
            if active=='claude':self.assertEqual(body['tool_choice']['name'],'match_lines')
            if active=='openai':self.assertEqual(body['response_format']['json_schema']['name'],'match_lines')

    def test_invalid_match_indices_do_not_write_lyrics(self):
        schema=json.loads(json.dumps(web.MATCH_TOOL['input_schema']));schema['properties']['matches'].update(minItems=2,maxItems=2);schema['properties']['matches']['items']['maximum']=2
        for values in [[2,1],[True,2],[-1,2],[1,3],[1.5,2],[1],['1',2]]:
            with self.assertRaises(P.UserError): A._validate({'matches':values},schema)
        for values in [[1,1],[0,2],[2,0]]:self.assertEqual(A._validate({'matches':values},schema),{'matches':values})

    def test_ai_edit_race_keeps_new_content_and_legacy_method_remains_available(self):
        def changed(*args):
            (self.song/'lyrics.lrc').write_text('user changed it')
            return {'matches':[1,2]},{'provider':'openai'}
        with patch.object(A,'ask_tool',side_effect=changed):
            r=self.client.post('/api/songs/song242/ai/align',json={'text':'春天來了\n春天來了'})
        self.assertEqual(r.status_code,400);self.assertEqual((self.song/'lyrics.lrc').read_text(),'user changed it')
        with patch.object(A,'ask_tool',return_value=({'times':[1,3]},{'provider':'gemini'})) as ask:
            r=self.client.post('/api/songs/song242/ai/align',json={'text':'春天來了\n春天來了','method':'legacy'})
        self.assertEqual(r.status_code,200,r.json);self.assertEqual(ask.call_args.args[1]['name'],'set_line_times')
        self.assertEqual(P.read_meta(self.song)['lyrics_source'],'gemini')

    def test_local_route_requires_audio_and_queues_without_api_calls(self):
        with patch.object(A,'_request') as send:
            r=self.client.post('/api/songs/song242/align/local',json={'text':'春天來了'})
        self.assertEqual(r.status_code,200,r.json);self.assertTrue(self.jobs.paused);send.assert_not_called()
        (self.song/'lead.flac').unlink()
        self.assertEqual(self.client.post('/api/songs/song242/align/local',json={'text':'春天來了'}).status_code,400)
        for value in [None,42,'']:
            self.assertEqual(self.client.post('/api/songs/song242/align/local',json={'text':value}).status_code,400)
