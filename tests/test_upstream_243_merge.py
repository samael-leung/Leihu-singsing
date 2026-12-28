"""MMS and advanced AI alignment coexist with original modes and never overwrite newer edits."""
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import numpy as np
import soundfile as sf
import app as web
import pipeline as P
import ai_api as A
import mms_align as M

class Upstream243Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root = Path(temp.name); self.lib = self.root/'library'; self.lib.mkdir()
        for obj, name, value in [(P,'LIB',self.lib),(P,'CONFIG_PATH',self.root/'config.json'),(A,'USAGE_PATH',self.root/'usage.json')]:
            p=patch.object(obj,name,value);p.start();self.addCleanup(p.stop)
        P.save_config(dict(P.DEFAULT_CONFIG,ai_mode='api',api_provider='openai',ai_setup_complete=True,
                           openai_api_key='fixture',anthropic_api_key='fixture',gemini_api_key='fixture',queue_paused=True))
        with patch.object(P.threading,'Thread'): self.jobs=P.Jobs(live_safe=True,pipeline=True)
        p=patch.object(web,'jobs',self.jobs);p.start();self.addCleanup(p.stop)
        self.client=web.app.test_client();self.song=self.lib/'song243';self.song.mkdir()
        P.write_meta(self.song,dict(id='song243',title='測試',duration=30,steps={'import':True,'separate':True,'pitch':True},lyrics_source='manual',notes=[]))
        self.old='[00:01.00]原歌詞\n';(self.song/'lyrics.lrc').write_text(self.old)
        (self.song/'lead.flac').touch()
        self.lines=['春天','來了'];self.out=[{'t':1.,'text':'春天','chars':[(0,1.),(1,1.4)]},{'t':3.,'text':'來了','chars':[(0,3.),(1,3.4)]}]
        self.check=[{'line':0,'reasons':['發音不清楚'],'low':[1]}]
        self.words=[[1,1.3,'春'],[1.4,1.7,'天'],[3,3.3,'來'],[3.4,3.7,'了']]
        (self.song/P.WORDS_FILE).write_text(json.dumps(self.words));(self.song/'lyrics_auto.lrc').write_text('[00:01.00]春天\n[00:03.00]來了\n')
        p=patch.object(P,'_onsets',return_value=(np.array([]),np.array([])));p.start();self.addCleanup(p.stop)

    def test_auto_aligned_saves_keep_each_provider_and_completion_time(self):
        for source in ['aligned', 'claude', 'ollama', 'openai', 'gemini']:
            P.update_meta(self.song, lyrics_source=source, align_method='legacy', aligned_at=123)
            r=self.client.put('/api/songs/song243/lyrics',json={'lrc':self.old,'aligned':True})
            self.assertEqual(r.status_code,200)
            meta=P.read_meta(self.song)
            self.assertEqual(meta['lyrics_source'],source)
            self.assertEqual(meta['aligned_at'],123)
        self.client.put('/api/songs/song243/lyrics',json={'lrc':self.old+'edited'})
        self.assertEqual(P.read_meta(self.song)['lyrics_source'],'manual')

    def test_mms_worker_keeps_low_confidence_positions_online_hints_and_cpu_during_live(self):
        P.update_meta(self.song,back_ranges=[[5,8]])
        units=[dict(line=0,pos=0,start=1,conf=.95),dict(line=0,pos=1,start=1.4,conf=.3,reasons=['發音不清楚']),dict(line=1,pos=0,start=3,conf=.9)]
        with patch('gpu_worker.call',return_value=units) as call,patch.object(P,'live_status',return_value={'hold':True}):
            out,check=P.mms_align_lines(self.song,self.lines,skip=[1])
        self.assertEqual(out[0]['chars'],[(0,1),(1,1.4)]);self.assertEqual(check,self.check)
        self.assertEqual(call.call_args.args,('mms',str(self.song),self.lines,[1],{},True));self.assertTrue(call.call_args.kwargs['cpu'])

    def test_default_local_mms_saves_review_flags_backup_and_existing_audio(self):
        original_audio=(self.song/'lead.flac').read_bytes()
        with patch.object(P,'mms_align_lines',return_value=(self.out,self.check)),patch.object(P,'ensure_words') as old:
            P.local_align_job('song243',self.lines)(Mock());old.assert_not_called()
        meta=P.read_meta(self.song);self.assertEqual(meta['align_method'],'mms');self.assertEqual(meta['align_check'],1)
        self.assertEqual(json.loads((self.song/P.CHECK_FILE).read_text())['texts'],self.lines)
        self.assertIn('<00:01.40>天',(self.song/'lyrics.lrc').read_text())
        self.assertEqual(next((self.song/'lyrics_history').glob('*.lrc')).read_text(),self.old)
        self.assertEqual((self.song/'lead.flac').read_bytes(),original_audio)

    def test_mms_failure_falls_back_to_retained_word_method(self):
        with patch.object(P,'mms_align_lines',side_effect=P.UserError('日文或模型無法使用')):
            P.local_align_job('song243',self.lines)(Mock())
        self.assertEqual(P.read_meta(self.song)['align_method'],'words')
        self.assertEqual(P.read_meta(self.song)['align_ratio'],1)

    def test_explicit_word_mode_skips_mms_and_clears_stale_review_flags(self):
        P.save_check(self.song,self.check,self.lines)
        with patch.object(P,'mms_align_lines') as mms:
            P.local_align_job('song243',self.lines,method='words')(Mock());mms.assert_not_called()
        self.assertFalse((self.song/P.CHECK_FILE).exists());self.assertEqual(P.read_meta(self.song)['align_check'],0)

    def test_manual_edit_during_mms_wins_without_running_fallback(self):
        P.save_check(self.song,self.check,['previous']);original=(self.song/P.CHECK_FILE).read_bytes()
        def edit(*a,**kw):
            (self.song/'lyrics.lrc').write_text('new user edit');return self.out,[]
        with patch.object(P,'mms_align_lines',side_effect=edit),patch.object(P,'ensure_words') as fallback:
            with self.assertRaisesRegex(P.UserError,'修改'):P.local_align_job('song243',self.lines)(Mock())
            fallback.assert_not_called()
        self.assertEqual((self.song/'lyrics.lrc').read_text(),'new user edit');self.assertEqual((self.song/P.CHECK_FILE).read_bytes(),original)

    def test_edit_while_queued_prevents_any_mms_work(self):
        run=P.local_align_job('song243',self.lines);(self.song/'lyrics.lrc').write_text('new user edit')
        with patch.object(P,'mms_align_lines') as mms:
            with self.assertRaisesRegex(P.UserError,'排隊'):run(Mock())
            mms.assert_not_called()

    def precise_data(self):
        return {'lines':[{'sung':True,'anchors':[[1,1],[2,2]],'start':None},{'sung':False,'anchors':[],'start':5}], 'notes':'測試提示'}

    def test_advanced_alignment_uses_each_selected_provider_and_skips_unsung_lines(self):
        for active in ['ollama','openai','claude','gemini']:
            with self.subTest(active=active):
                P.save_config(dict(P.load_config(),ai_mode='local' if active=='ollama' else 'api',api_provider=active,claude_model='chosen-claude'))
                data=self.precise_data();text=json.dumps(data)
                reply={'ollama':{'message':{'content':text},'done':True,'done_reason':'stop'},
                       'openai':{'choices':[{'message':{'content':text},'finish_reason':'stop'}]},
                       'claude':{'content':[{'type':'tool_use','name':'align_chars','input':data}],'stop_reason':'tool_use'},
                       'gemini':{'candidates':[{'content':{'parts':[{'text':text}]},'finishReason':'STOP'}]}}[active]
                with patch.object(A,'_request',return_value=reply) as send,patch.object(P,'mms_align_lines',return_value=(self.out,self.check)) as mms:
                    r=self.client.post('/api/songs/song243/ai/align',json={'text':'春天\n來了','method':'precise'})
                self.assertEqual(r.status_code,200,r.json);self.assertIn('第 2 句',r.json['note'])
                self.assertEqual(mms.call_args.kwargs['skip'],[1]);self.assertEqual(P.read_meta(self.song)['lyrics_source'],active)
                self.assertEqual(P.read_meta(self.song)['align_method'],'precise+mms')
                body=send.call_args.args[1]
                if active=='claude':
                    self.assertTrue(body['stream']);self.assertEqual(body['model'],'chosen-claude');self.assertNotIn('thinking',body)
                    self.assertEqual(body['tool_choice'],{'type':'auto'})
                if active=='openai':self.assertEqual(body['response_format']['json_schema']['name'],'align_chars')

    def test_advanced_invalid_ids_are_rejected_without_changing_lyrics(self):
        for anchors in [[[1,99]],[[99,1]],[[True,1]],[[2,2],[1,1]]]:
            data=self.precise_data();data['lines'][0]['anchors']=anchors
            with patch.object(A,'ask_tool',return_value=(data,{'provider':'openai'})),patch.object(P,'mms_align_lines') as mms:
                r=self.client.post('/api/songs/song243/ai/align',json={'text':'春天\n來了','method':'precise'})
            self.assertEqual(r.status_code,400,r.json);mms.assert_not_called();self.assertEqual((self.song/'lyrics.lrc').read_text(),self.old)

    def test_advanced_completion_keeps_new_user_edits_and_previous_flags(self):
        P.save_check(self.song,self.check,['previous']);check=(self.song/P.CHECK_FILE).read_bytes()
        def edit(*a,**kw):
            (self.song/'lyrics.lrc').write_text('new user edit');return self.out,[]
        with patch.object(A,'ask_tool',return_value=(self.precise_data(),{'provider':'openai'})),patch.object(P,'mms_align_lines',side_effect=edit):
            r=self.client.post('/api/songs/song243/ai/align',json={'text':'春天\n來了','method':'precise'})
        self.assertEqual(r.status_code,400);self.assertEqual((self.song/'lyrics.lrc').read_text(),'new user edit')
        self.assertEqual((self.song/P.CHECK_FILE).read_bytes(),check)

    def test_review_api_resolves_flags_and_local_method_rejects_unknown_mode(self):
        P.save_check(self.song,self.check,self.lines)
        self.assertEqual(self.client.get('/api/songs/song243/align/check').json['lines'],self.check)
        self.assertEqual(self.client.post('/api/songs/song243/align/check/resolve',json={'text':'春天'}).status_code,200)
        self.assertEqual(self.client.get('/api/songs/song243/align/check').json['lines'],[])
        self.assertEqual(self.client.post('/api/songs/song243/align/local',json={'text':'春天','method':'unknown'}).status_code,400)

    def test_chorus_ranges_move_the_requested_audio_and_reject_invalid_input(self):
        sr=8000;lead=np.full((sr*3,2),.1,dtype=np.float32);back=np.zeros_like(lead)
        sf.write(self.song/'lead.flac',lead,sr);sf.write(self.song/'back.flac',back,sr)
        r=self.client.post('/api/songs/song243/back-ranges',json={'ranges':[[1,2]]});self.assertEqual(r.status_code,200,r.json)
        self.assertTrue(P.apply_back_ranges(self.song))
        a,_=sf.read(self.song/'lead.flac');b,_=sf.read(self.song/'back.flac')
        self.assertLess(abs(a[int(1.5*sr),0]),.001);self.assertAlmostEqual(b[int(1.5*sr),0],.1,places=3)
        self.assertAlmostEqual(a[int(.5*sr),0],.1,places=3)
        for ranges in ['bad',[[True,2]],[[-1,2]],[[2,1]],[[1,float('nan')]],[[1]]]:
            self.assertEqual(self.client.post('/api/songs/song243/back-ranges',json={'ranges':ranges}).status_code,400)
        self.assertEqual(P.read_meta(self.song)['back_ranges'],[[1,2]])

    def test_lyric_backup_retains_original_and_caps_history(self):
        history=self.song/'lyrics_history';history.mkdir()
        for i in range(45):
            f=history/f'lyrics_20000101_{i:06}.lrc';f.write_text(str(i));os.utime(f,(1,1))
        P.atomic_write_text(self.song/'lyrics.lrc','replacement')
        backups=list(history.glob('*.lrc'));self.assertEqual(len(backups),40);self.assertTrue(any(f.read_text()==self.old for f in backups))

class StreamingTests(unittest.TestCase):
    def test_mms_real_ctc_kernel_aligns_units_without_model_download(self):
        # Exercise torchaudio's actual CTC kernel with controlled acoustic scores.
        em=np.full((100,4),-8,dtype=np.float32);em[:,0]=-.01
        for a,b,token in [(1,4,3),(10,20,1),(30,40,2),(60,64,3)]:
            em[a:b,0]=-8;em[a:b,token]=-.01
        with patch.object(M,'_load_model',return_value=(None,{'-':0,'a':1,'b':2,'*':3})):
            units=M.force_align(em,.02,['a b','not sung'],Path('unused'),'cpu',skip=[1])
        self.assertEqual([u['text'] for u in units],['a','b'])
        self.assertEqual([u['pos'] for u in units],[0,2]);self.assertEqual([u['line'] for u in units],[0,0])
        self.assertAlmostEqual(units[0]['start'],.2);self.assertAlmostEqual(units[1]['start'],.6)
        self.assertTrue(all(u['ctc']>.9 for u in units))

    def test_japanese_fallback_and_reused_model_folder_avoid_download(self):
        with patch('gpu_worker.call') as call:
            with self.assertRaises(P.UserError):P.mms_align_lines(Path('unused'),['君の声'])
            call.assert_not_called()
        with tempfile.TemporaryDirectory() as td:
            models=Path(td)/'models';alt=Path(td)/'shared';checkpoint=alt/'hub/checkpoints/model.pt'
            checkpoint.parent.mkdir(parents=True);checkpoint.touch();(models/'mms').mkdir(parents=True)
            (models/'mms/use_dir.txt').write_text(str(alt))
            with patch('urllib.request.urlopen') as get:M.ensure_model(models);get.assert_not_called()
            self.assertEqual(M.model_file(models),checkpoint)

    def test_claude_stream_assembles_tool_arguments_and_usage(self):
        events=[{'type':'message_start','message':{'usage':{'input_tokens':12}}},
                {'type':'content_block_start','index':0,'content_block':{'type':'thinking','thinking':''}},
                {'type':'content_block_delta','index':0,'delta':{'type':'thinking_delta','thinking':'private'}},
                {'type':'content_block_start','index':1,'content_block':{'type':'tool_use','name':'align_chars','input':{}}},
                {'type':'content_block_delta','index':1,'delta':{'type':'input_json_delta','partial_json':'{"lines":'}},
                {'type':'content_block_delta','index':1,'delta':{'type':'input_json_delta','partial_json':'[],"notes":"好"}'}},
                {'type':'message_delta','delta':{'stop_reason':'tool_use'},'usage':{'output_tokens':7}}, {'type':'message_stop'}]
        stream=io.BytesIO(''.join('data: '+json.dumps(e)+'\n\n' for e in events).encode())
        r=A._read_anthropic_stream(stream);self.assertEqual(r['usage'],{'input_tokens':12,'output_tokens':7})
        self.assertEqual(r['content'][1]['input'],{'lines':[],'notes':'好'});self.assertEqual(r['stop_reason'],'tool_use')
        with self.assertRaisesRegex(P.UserError,'中斷'):A._read_anthropic_stream(io.BytesIO(b'data: {"type":"ping"}\n'))

    def test_stream_error_is_sanitized(self):
        with self.assertRaises(P.UserError) as caught:
            A._read_anthropic_stream(io.BytesIO(b'data: {"type":"error","error":{"message":"sensitive"}}\n'))
        self.assertNotIn('sensitive',str(caught.exception))
