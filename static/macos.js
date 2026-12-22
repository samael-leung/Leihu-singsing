/* Platform-only UI additions; the upstream playback and editing code is retained. */
(async()=>{
  let platform;
  try{platform=await api('/api/mac/platform');}catch{return;}
  if(!platform.macos)return;
  document.documentElement.dataset.platform='macos';
  const note=document.createElement('p');note.className='hint';note.id='mac-runtime-note';
  note.textContent=`macOS · ${platform.architecture==='arm64'?'Apple Silicon':'Intel'} · CPU 音訊處理。Ctrl＝⌃、Alt＝⌥、Win＝⌘。麥克風請允許目前使用的瀏覽器。`;
  document.querySelector('[data-pane="general"]')?.prepend(note);
  const help=document.createElement('p');help.className='hint';help.id='mac-hotkey-note';
  help.textContent='全域快捷鍵由 Start-Mac.command 啟動。首次使用需在「隱私權與安全性」允許 Terminal／Python 的輔助使用與輸入監控；F21～F24、Pause、ScrollLock 沒有 Mac 實體鍵碼。';
  document.getElementById('hk-msg')?.after(help);
  const picker=document.getElementById('st-pick');
  if(picker){
    const nativePicker=async()=>{
      try{const result=await api('/api/mac/pick-folder',{json:{start:document.getElementById('st-target').value}});
        if(result.path){const input=document.getElementById('st-target');input.value=result.path;input.dispatchEvent(new Event('input',{bubbles:true}));}}
      catch(e){toast(e.message);}
    };
    // Upstream hides this button without pywebview; provide a native picker in Chrome too.
    const observe=new MutationObserver(()=>{if(picker.hidden)picker.hidden=false;});observe.observe(picker,{attributes:true,attributeFilter:['hidden']});
    picker.hidden=false;picker.onclick=nativePicker;
  }
  const client=crypto.randomUUID();let seq=0,pending=false;
  const timer=setInterval(async()=>{
    if(pending)return;pending=true;
    try{const result=await api(`/api/mac/hotkeys/poll?client=${encodeURIComponent(client)}&after=${seq}&focused=${document.hasFocus()?1:0}`);
      seq=result.seq;for(const command of result.commands||[])window.liveHotkey?.(command.action);
    }catch{}finally{pending=false;}
  },400);
  window.addEventListener('pagehide',()=>clearInterval(timer));
})();
