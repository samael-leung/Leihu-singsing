/* Background music is configured independently of AI/model settings. */
(() => {
  const el=id=>document.getElementById(id),dialog=el('bgm-settings');
  let editing=false;
  const labels={off:'背景音樂已關閉',empty:'資料夾裡還沒有可播放的音樂',paused:'練唱中，背景音樂已暫停',waiting:'另一個練唱台視窗負責播放背景音樂',loading:'背景音樂載入中…',blocked:'請點一下視窗或按「繼續播放」啟動背景音樂',error:'無法播放資料夾中的音樂，請檢查檔案格式',offline:'暫時無法連線，背景音樂已暫停'};
  const player=globalThis.backgroundMusic=new BackgroundMusicController({
    request:(path,body)=>api(path,body?{json:body}:{}),audio:new Audio(),getContext:ac,
    onChange(p){
      el('bgm-status').textContent=p.status==='playing'?`正在播放：${p.current?.name||''}`:(labels[p.status]||'準備背景音樂…');
      el('btn-bgm').classList.toggle('on',p.enabled);
      el('btn-bgm').title=el('bgm-status').textContent;
      el('bgm-unlock').hidden=p.status!=='blocked';
      if(!editing){
        el('bgm-enabled').checked=p.enabled;el('bgm-folder').value=p.folder||'';
        el('bgm-volume').value=Math.round((p.volume??.2)*100);el('bgm-volume-n').textContent=el('bgm-volume').value+'%';
      }
    }
  });
  function tracks(){
    el('bgm-files').replaceChildren();
    for(const track of player.tracks){const li=document.createElement('li');li.textContent=track.name;el('bgm-files').append(li);}
    el('bgm-count').textContent=`${player.tracks.length} 首音樂`;
    el('bgm-warning').textContent=player.warning||'';
  }
  function picker(){el('bgm-pick').hidden=!window.pywebview?.api?.pick_folder;}
  window.addEventListener('pywebviewready',picker);picker();
  el('btn-bgm').onclick=async()=>{
    editing=false;dialog.hidden=false;picker();el('bgm-enabled').focus();
    try{await player.refresh();tracks();}catch(e){el('bgm-warning').textContent=e.message;}
  };
  for(const id of ['bgm-enabled','bgm-folder','bgm-volume'])el(id).addEventListener('input',()=>{editing=true;});
  el('bgm-volume').addEventListener('input',()=>{
    el('bgm-volume-n').textContent=el('bgm-volume').value+'%';player.audio.volume=Number(el('bgm-volume').value)/100;
  });
  el('bgm-pick').onclick=async()=>{
    try{const folder=await window.pywebview.api.pick_folder(el('bgm-folder').value);if(folder){el('bgm-folder').value=folder;editing=true;}}
    catch(e){el('bgm-warning').textContent=e.message;}
  };
  el('bgm-save').onclick=async()=>{
    el('bgm-save').disabled=true;
    try{
      const state=await api('/api/background-music',{json:{enabled:el('bgm-enabled').checked,folder:el('bgm-folder').value.trim(),volume:Number(el('bgm-volume').value)/100}});
      editing=false;player.blocked=false;player.configure(state);tracks();await player.report();player.wake();
      toast('背景音樂設定已儲存');
    }catch(e){el('bgm-warning').textContent=e.message;}
    finally{el('bgm-save').disabled=false;}
  };
  el('bgm-unlock').onclick=()=>player.wake();
  el('bgm-close').onclick=()=>{editing=false;dialog.hidden=true;player.audio.volume=player.volume;el('btn-bgm').focus();};
  dialog.addEventListener('click',e=>{if(e.target===dialog)el('bgm-close').click();});
  el('btn-bgm').addEventListener('keydown',e=>e.stopPropagation());
  document.addEventListener('keydown',e=>{
    if(dialog.hidden)return;
    e.stopPropagation();
    if(e.key==='Escape'){e.preventDefault();el('bgm-close').click();}
  },true);
  // Chromium may need the first trusted gesture; no repeated autoplay retries.
  document.addEventListener('pointerup',()=>player.wake());
  document.addEventListener('keydown',()=>player.wake());
  const interval=setInterval(()=>player.report(),1000);
  window.addEventListener('pagehide',()=>{clearInterval(interval);player.dispose();});
  player.init(!!(S.playing||S.wantPlay||S.rec)).then(tracks).catch(e=>{el('bgm-warning').textContent=e.message;});
})();
