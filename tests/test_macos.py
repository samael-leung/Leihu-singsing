import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock,patch
import zipfile
from flask import Flask
import macos_runtime as M
import macos_hotkeys as K
import macos_launcher as L

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('mac_updater',ROOT/'tools/update-mac.py');U=importlib.util.module_from_spec(spec);spec.loader.exec_module(U)

def archive(files):
 import hashlib
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w') as z:
  for name,data in files.items():z.writestr('LeihuLiantai-macOS/'+name,data)
  z.writestr('LeihuLiantai-macOS/package-manifest.json',json.dumps(dict(files={n:hashlib.sha256(v).hexdigest() for n,v in files.items()})))
 return out.getvalue()

class MacRuntimeTests(unittest.TestCase):
 def setUp(self):
  (ROOT/'.macos-build').mkdir(exist_ok=True);self.tmp=tempfile.TemporaryDirectory(dir=ROOT/'.macos-build');self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  (self.root/'MACOS_VERSION').write_text('1')
 def test_architecture_accepts_native_arm_and_intel(self):
  for arch in ['arm64','x86_64']:self.assertEqual(M.architecture(arch),arch)
  with self.assertRaises(RuntimeError):M.architecture('i386')
 def test_cpu_separator_disables_mps_cuda_and_coreml_for_both_package_profiles(self):
  class Base:
   def __init__(self,**kwargs):self.params=kwargs
  torch=types.SimpleNamespace(device=lambda s:types.SimpleNamespace(type=s))
  with patch.dict(sys.modules,torch=torch):
   for arch in ['arm64','x86_64']:
    sep=M.cpu_separator(Base)();sep.use_autocast=True;sep.setup_accelerated_inferencing_device()
    self.assertEqual(sep.torch_device.type,'cpu');self.assertEqual(sep.onnx_execution_provider,['CPUExecutionProvider']);self.assertFalse(sep.use_autocast)
    self.assertEqual(sep.params['mdxc_params']['batch_size'],1)
 def test_folder_picker_passes_paths_as_arguments_and_cancel_is_not_an_error(self):
  folder=self.root/'含空白 "與引號"';folder.mkdir()
  with patch.object(M.subprocess,'run',return_value=types.SimpleNamespace(returncode=0,stdout=str(folder)+'\n',stderr='')) as run:
   self.assertEqual(M.choose_folder(str(folder)),str(folder));self.assertEqual(run.call_args.args[0][-1],str(folder))
  with patch.object(M.subprocess,'run',return_value=types.SimpleNamespace(returncode=1,stdout='',stderr='User canceled. (-128)')):self.assertEqual(M.choose_folder(''),'')
 def test_app_mode_uses_a_dedicated_mac_browser_profile_and_default_browser_fallback(self):
  with patch.object(M,'app_browser',return_value='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),patch.object(M.subprocess,'Popen') as launch:
   self.assertTrue(M.open_app('http://127.0.0.1:8765/',self.root));self.assertIn('--app=http://127.0.0.1:8765/',launch.call_args.args[0]);self.assertIn('--user-data-dir='+str(self.root/'.appwin'),launch.call_args.args[0])
  with patch.object(M,'app_browser',return_value=None),patch.object(M.subprocess,'Popen') as launch:
   self.assertFalse(M.open_app('http://127.0.0.1:8765/',self.root));self.assertEqual(launch.call_args.args[0],['/usr/bin/open','http://127.0.0.1:8765/'])
 def test_obs_streamlabs_process_names_are_detected_on_mac(self):
  result=types.SimpleNamespace(returncode=0,stdout='/Applications/OBS.app/Contents/MacOS/OBS\n/Applications/Streamlabs Desktop.app/Contents/MacOS/Streamlabs\n')
  with patch.object(M.subprocess,'run',return_value=result):self.assertEqual(M.running_apps(['obs64.exe','Streamlabs OBS.exe','vMix64.exe']),['obs64.exe','Streamlabs OBS.exe'])
 def test_external_volume_paths_work_with_the_upstream_storage_picker(self):
  with patch('pathlib.Path.glob',return_value=[self.root]):
   drives=M.volumes()
  row=next(row for row in drives if row['path']==str(self.root)+'/')
  self.assertEqual(Path(row['path']+'雷虎練唱台資料').parent,self.root)
 def test_hotkeys_preserve_actions_modifiers_and_explicitly_report_keys_without_mac_codes(self):
  mapping,failed=K.bindings(dict(hotkeys={'play':'Ctrl+Alt+Space','flag':'Win+F13','plus':'F24'}))
  self.assertEqual(mapping[(K.MODIFIERS['Ctrl']|K.MODIFIERS['Alt'],49)],'play');self.assertIn('plus',failed)
  self.assertEqual(mapping[(K.MODIFIERS['Win'],105)],'flag');self.assertEqual(K.bindings({},paused=True),({},[]))
  self.assertEqual(K.bindings(dict(global_hotkeys=False)),({},[]))
 def test_only_the_last_focused_practice_window_receives_a_global_key(self):
  commands=M.HotkeyCommands();commands.poll('first',0,True);commands.poll('second',0,False);commands.send('play')
  self.assertEqual(commands.poll('first',0,False)['commands'][0]['action'],'play');self.assertEqual(commands.poll('second',0,False)['commands'],[])
  commands.poll('second',1,True);commands.send('now');self.assertEqual(commands.poll('second',1,False)['commands'][0]['action'],'now')
 def test_native_hotkey_endpoint_requires_its_session_secret_and_valid_action(self):
  app=Flask(__name__);M.register(app,self.root);client=app.test_client()
  with patch.dict(os.environ,LEIHU_MAC_HOTKEY_TOKEN='fixture-token'):
   self.assertEqual(client.post('/api/mac/hotkeys/send',json={'action':'play'}).status_code,403)
   client.get('/api/mac/hotkeys/poll?client=first&focused=1');headers={'X-Leihu-Mac-Token':'fixture-token'}
   self.assertEqual(client.post('/api/mac/hotkeys/send',json={'action':'bad'},headers=headers).status_code,400)
   self.assertEqual(client.post('/api/mac/hotkeys/send',json={'action':'play'},headers=headers).status_code,200)
   self.assertEqual(client.get('/api/mac/hotkeys/poll?client=first&after=0').json['commands'][0]['action'],'play')
 def test_launcher_reuses_the_same_installation_and_skips_occupied_ports(self):
  with patch.object(L,'existing',side_effect=lambda root,port:port==8768):self.assertEqual(L.choose_port(self.root),(8768,True))
  with patch.object(L,'existing',return_value=False):
   port,reuse=L.choose_port(self.root);self.assertGreater(port,0);self.assertFalse(reuse)
 def test_failed_backend_reports_startup_error_and_owned_process_group_is_cleaned_up(self):
  proc=Mock();proc.poll.return_value=1
  with self.assertRaisesRegex(RuntimeError,'啟動失敗'):L.wait_ready(self.root,8765,proc)
  proc.poll.return_value=None;proc.pid=1234
  with patch.object(L.os,'killpg') as kill:L.stop(proc);kill.assert_called_once_with(1234,L.signal.SIGTERM)
 def test_code_updates_keep_songs_settings_models_and_keys_and_create_backups(self):
  for name,data in [('config.json',b'private'),('library/song/audio.flac',b'song'),('models/existing',b'model'),('app.py',b'old code')]:
   p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
  backup=U.install(self.root,archive({'app.py':b'new code','Start-Mac.command':b'#!/bin/bash\n'}))
  self.assertEqual((self.root/'config.json').read_bytes(),b'private');self.assertEqual((self.root/'library/song/audio.flac').read_bytes(),b'song');self.assertEqual((self.root/'models/existing').read_bytes(),b'model')
  self.assertEqual((self.root/'app.py').read_bytes(),b'new code');self.assertEqual((backup/'app.py').read_bytes(),b'old code');self.assertTrue((self.root/'Start-Mac.command').stat().st_mode&stat.S_IXUSR)
 def test_update_rejects_personal_paths_traversal_and_digest_mismatch(self):
  for name in ['config.json','library/song.flac','../outside','static/../../config.json','/tmp/app.py']:
   with self.assertRaises(ValueError,msg=name):U.package(archive({name:b'bad'}))
  data=io.BytesIO()
  with zipfile.ZipFile(data,'w') as z:
   z.writestr('LeihuLiantai-macOS/app.py',b'changed');z.writestr('LeihuLiantai-macOS/package-manifest.json',json.dumps({'files':{'app.py':'0'*64}}))
  with self.assertRaises(ValueError):U.package(data.getvalue())
 def test_copied_windows_storage_paths_use_local_mac_data_without_rewriting_settings(self):
  import pipeline as P
  config=self.root/'config.json';original=json.dumps(dict(library_dir='F:\\歌曲',models_dir='D:\\模型'));config.write_text(original)
  old=(P.LIB,P.MODELS)
  try:
   with patch.object(P,'CONFIG_PATH',config),patch.object(P,'DEFAULT_LIB',self.root/'library'),patch.object(P,'DEFAULT_MODELS',self.root/'models'),patch.object(P.sys,'platform','darwin'):
    P._apply_storage();self.assertEqual(P.LIB,self.root/'library');self.assertEqual(P.MODELS,self.root/'models')
   self.assertEqual(config.read_text(),original)
  finally:P.LIB,P.MODELS=old
 def test_source_scripts_are_executable_and_match_both_native_dependency_profiles(self):
  for name in ['Install-Mac.command','Start-Mac.command','Repair-Mac.command','Update-Mac.command','setup/install-mac.sh','setup/start-mac.sh','setup/update-mac.sh']:
   self.assertTrue((ROOT/name).stat().st_mode&stat.S_IXUSR);subprocess.run(['bash','-n',str(ROOT/name)],check=True)
  intel=(ROOT/'requirements-mac-x86_64.txt').read_text();arm=(ROOT/'requirements-mac-arm64.txt').read_text()
  self.assertIn('torch==2.2.2',intel);self.assertIn('ctranslate2==4.0.0',intel);self.assertIn('torch==2.8.0',arm);self.assertIn('audio-separator[cpu]==0.30.2',arm)

if __name__=='__main__':unittest.main()
