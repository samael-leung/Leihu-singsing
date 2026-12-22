/* One idle player; practice always silences it synchronously, before loading song audio. */
(function(root,factory){
  if(typeof module==='object'&&module.exports)module.exports=factory();
  else root.BackgroundMusicController=factory();
})(typeof globalThis!=='undefined'?globalThis:this,function(){
  class BackgroundMusicController {
    constructor({request,audio,getContext,onChange=()=>{},session=globalThis.crypto?.randomUUID?.()||String(Date.now())+Math.random(),setTimer=(fn,ms)=>setTimeout(fn,ms),clearTimer=id=>clearTimeout(id)}) {
      Object.assign(this,{request,audio,getContext,onChange,session,setTimer,clearTimer});
      this.enabled=false;this.tracks=[];this.index=0;this.busy=false;this.allowed=false;this.remoteBusy=false;
      this.seq=0;this.generation=0;this.failed=new Set();this.status='off';this.closed=false;
      audio.preload='none';
      audio.addEventListener('ended',()=>{if(this.closed)return;this.next();});
      audio.addEventListener('error',()=>{if(this.loaded===this.current?.id)this.fail(this.loaded);});
      audio.addEventListener('playing',()=>{if(this.busy||!this.allowed||!this.enabled)this.audio.pause();});
    }
    get current(){return this.tracks[this.index];}
    emit(status){this.status=status;this.onChange(this);}
    stop(){this.generation++;this.pending=false;if(this.timer)this.clearTimer(this.timer);this.timer=null;this.audio.pause();}
    configure(state){
      const previous=this.current?.id;
      this.stop();Object.assign(this,{enabled:state.enabled,folder:state.folder,volume:state.volume,version:state.version,warning:state.warning});
      this.tracks=state.tracks||[];this.failed.clear();
      const found=this.tracks.findIndex(t=>t.id===previous);
      this.index=found<0?0:found;
      if(found<0||this.audio.error){this.audio.removeAttribute('src');this.audio.load();this.loaded=null;}
      this.audio.volume=this.volume;
      this.sync();
    }
    async refresh(){
      if(this.refreshing)return this.refreshing;
      this.refreshing=this.request('/api/background-music').then(state=>{if(!this.closed)this.configure(state);return state;});
      try{return await this.refreshing;}finally{this.refreshing=null;}
    }
    async report(){
      if(this.closed)return;
      const seq=++this.seq;
      try{
        const grant=await this.request('/api/background-music/session',{session:this.session,seq,busy:this.busy});
        if(this.closed||seq!==this.seq)return;
        if(grant.version!==this.version)await this.refresh();
        if(this.closed||seq!==this.seq)return;
        this.allowed=grant.allowed;this.remoteBusy=grant.busy;this.sync();
      }catch(e){if(!this.closed&&seq===this.seq){this.allowed=false;this.stop();this.emit(this.enabled?'offline':'off');}}
    }
    setBusy(busy){
      if(this.closed)return;
      if(busy){this.busy=true;this.stop();this.emit(this.enabled?'paused':'off');}
      else{this.busy=false;this.sync();}
      this.report();
    }
    sync(){
      if(!this.enabled){this.stop();this.emit('off');return;}
      if(this.busy||this.remoteBusy){this.stop();this.emit('paused');return;}
      if(!this.tracks.length){this.stop();this.emit('empty');return;}
      if(!this.allowed){this.stop();this.emit('waiting');return;}
      if(this.blocked){this.emit('blocked');return;}
      if(this.failed.size>=this.tracks.length){this.emit('error');return;}
      if(this.pending||!this.audio.paused||this.timer)return;
      this.emit('loading');
      this.timer=this.setTimer(()=>{this.timer=null;this.start();},200);
    }
    start(){
      if(this.closed||!this.enabled||this.busy||this.remoteBusy||!this.allowed||this.pending)return;
      if(!this.audio.paused&&(!this.context||this.context.state==='running'))return;
      const track=this.current;if(!track)return;
      if(this.failed.has(track.id)){this.next();return;}
      const generation=this.generation;
      if(this.loaded!==track.id){this.audio.src=track.url;this.loaded=track.id;}
      this.pending=true;this.emit('loading');
      try{
        if(this.getContext){
          this.context=this.getContext();
          if(!this.source){this.source=this.context.createMediaElementSource(this.audio);this.source.connect(this.context.destination);}
          this.context.resume().catch(()=>{});
        }
        Promise.resolve(this.audio.play()).then(()=>{
          if(generation!==this.generation)return;
          this.pending=false;
          if(this.closed||this.busy||this.remoteBusy||!this.allowed||!this.enabled){this.audio.pause();return;}
          if(this.context&&this.context.state!=='running'){this.audio.pause();this.blocked=true;this.emit('blocked');return;}
          this.emit('playing');
        }).catch(e=>this.rejected(e,generation,track.id));
      }catch(e){this.rejected(e,generation,track.id);}
    }
    rejected(error,generation,id){
      if(generation!==this.generation||this.closed)return;
      this.pending=false;
      if(error?.name==='NotAllowedError'){this.audio.pause();this.blocked=true;this.emit('blocked');}
      else if(error?.name!=='AbortError')this.fail(id);
    }
    fail(id){
      if(this.closed||!id||id!==this.current?.id||this.failed.has(id))return;
      this.failed.add(id);this.next();
    }
    next(){
      this.stop();
      if(this.tracks.length){this.index=(this.index+1)%this.tracks.length;this.loaded=null;}
      this.sync();
    }
    wake(){
      if(this.closed||!this.enabled||this.busy||this.remoteBusy||!this.allowed)return;
      this.blocked=false;this.context?.resume().catch(()=>{});
      if(this.timer){this.clearTimer(this.timer);this.timer=null;}
      this.start();
    }
    async init(busy=false){this.busy=busy;await this.refresh();await this.report();}
    dispose(){
      this.closed=true;this.stop();this.source?.disconnect();
      return this.request('/api/background-music/session',{session:this.session,seq:++this.seq,busy:false,close:true}).catch(()=>{});
    }
  }
  return BackgroundMusicController;
});
