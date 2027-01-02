const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const Controller=require('../static/background-music');
class Audio {
 constructor(){this.paused=true;this.currentTime=0;this.events={};this.calls=0;this._src='';}
 set src(v){this._src=v;this.currentTime=0;}get src(){return this._src;}
 addEventListener(k,fn){this.events[k]=fn;}removeAttribute(){this._src='';this.currentTime=0;}load(){}
 pause(){this.paused=true;}
 play(){this.calls++;if(this.result)return this.result();this.paused=false;return Promise.resolve();}
}
const state={enabled:true,folder:'music',volume:.3,version:'1',tracks:[{id:'one',name:'01.wav',url:'/one'},{id:'two',name:'02.wav',url:'/two'}]};
const settle=async()=>{for(let i=0;i<8;i++)await Promise.resolve();};
async function fixture(){
 const audio=new Audio(),timers=new Map();let next=0,grant=true;
 const context={state:'running',destination:{},connections:0,resume:()=>Promise.resolve(),createMediaElementSource(){this.connections++;return {connect(){},disconnect(){}}}};
 const c=new Controller({audio,getContext:()=>context,session:'fixture',setTimer:fn=>{timers.set(++next,fn);return next;},clearTimer:id=>timers.delete(id),
 request:async(path,body)=>body?{allowed:grant&&!body.busy,busy:body.busy,version:'1'}:state});
 const flush=async()=>{const work=[...timers.values()];timers.clear();for(const fn of work)fn();await settle();};
 await c.init();await flush();return {c,audio,flush,context,timers,grant:v=>grant=v};
}
test('idle music plays, pauses synchronously before practice, and resumes from its exact previous position',async()=>{
 const {c,audio,flush,context}=await fixture();assert.equal(c.status,'playing');audio.currentTime=18.75;
 c.setBusy(true);assert.equal(audio.paused,true);await settle();await flush();assert.equal(audio.paused,true);
 c.setBusy(false);await settle();await flush();assert.equal(audio.paused,false);assert.equal(audio.currentTime,18.75);assert.equal(context.connections,1);
});
test('an ended file advances in order and the last file loops back to the first',async()=>{
 const {c,audio,flush}=await fixture();audio.paused=true;audio.events.ended();assert.notEqual(c.status,'playing');await flush();assert.equal(c.current.id,'two');assert.equal(audio.src,'/two');
 audio.paused=true;audio.events.ended();await flush();assert.equal(c.current.id,'one');assert.equal(audio.currentTime,0);
});
test('turning the feature off silences it and empty folders do not attempt playback',async()=>{
 const {c,audio,flush}=await fixture();c.configure({...state,enabled:false});await flush();assert.equal(audio.paused,true);assert.equal(c.status,'off');
 const calls=audio.calls;c.configure({...state,tracks:[]});await flush();assert.equal(c.status,'empty');assert.equal(audio.calls,calls);
});
test('a late media play completion cannot start music during practice',async()=>{
 const {c,audio,flush}=await fixture();c.setBusy(true);await settle();let finish;
 audio.result=()=>new Promise(resolve=>finish=()=>{audio.paused=false;audio.events.playing();resolve()});
 c.setBusy(false);await settle();await flush();c.setBusy(true);finish();await settle();assert.equal(audio.paused,true);
});
test('a blocked autoplay waits for a user gesture and repeated polling does not retry',async()=>{
 const {c,audio,flush}=await fixture();c.stop();audio.result=()=>Promise.reject(Object.assign(new Error(),{name:'NotAllowedError'}));
 c.start();await settle();assert.equal(c.status,'blocked');const calls=audio.calls;await c.report();await flush();assert.equal(audio.calls,calls);
 audio.result=null;c.wake();await settle();assert.equal(c.status,'playing');
});
test('unplayable files are skipped once and an entirely unplayable folder stops retrying',async()=>{
 const {c,audio,flush}=await fixture();c.stop();audio.result=()=>Promise.reject(Object.assign(new Error(),{name:'NotSupportedError'}));
 c.start();await settle();await flush();await flush();assert.equal(c.status,'error');assert.equal(c.failed.size,2);
 const calls=audio.calls;await c.report();await flush();assert.equal(audio.calls,calls);
});
test('refresh keeps the current track and position, while changing the folder selects a new track',async()=>{
 const {c,audio,flush}=await fixture();audio.currentTime=9;c.configure(state);await flush();assert.equal(audio.currentTime,9);
 c.configure({...state,tracks:[{id:'new',url:'/new',name:'New'}]});await flush();assert.equal(audio.src,'/new');assert.equal(audio.currentTime,0);
});
test('a lost lease or server connection silences the player',async()=>{
 const f=await fixture();f.grant(false);await f.c.report();assert.equal(f.audio.paused,true);assert.equal(f.c.status,'waiting');
 f.c.request=async()=>{throw new Error('offline')};await f.c.report();assert.equal(f.c.status,'offline');assert.equal(f.audio.paused,true);
});
test('rescanning after a media error reloads the file, and late errors between tracks do not skip the next file',async()=>{
 const {c,audio,flush}=await fixture();audio.error={code:4};c.configure(state);assert.equal(c.loaded,null);
 audio.error=null;await flush();assert.equal(c.status,'playing');
 audio.paused=true;audio.events.ended();audio.events.error();await flush();assert.equal(c.current.id,'two');assert.equal(c.failed.size,0);
});
test('real practice hooks silence background music even while song audio is loading and release it on pause',()=>{
 const source=fs.readFileSync('static/app.js','utf8'),events=[];
 const context={window:{},S:{loadingAudio:true,bufs:{},nodes:{},playing:false},backgroundMusic:{setBusy:x=>events.push(x)},$:()=>({textContent:''}),toast(){},stopNodes(){},overlaySync(){},cur:()=>0,stopRecording(){}};
 vm.runInNewContext(source.slice(source.indexOf('function play('),source.indexOf('/* 1.4.5：音量標準化')),context);
 const p=source.indexOf('function pause(');vm.runInNewContext(source.slice(p,source.indexOf('function seek(',p)),context);
 context.play();assert.equal(context.S.wantPlay,true);assert.deepEqual(events,[true]);context.pause();assert.deepEqual(events,[true,false]);
});
