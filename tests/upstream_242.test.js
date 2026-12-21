const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const src=fs.readFileSync('static/app.js','utf8');
test('readable lyric editor preserves repeated-verse word times and shifts a retimed line',()=>{
 const c=vm.createContext({lrcTime:t=>`${String(Math.floor(t/60)).padStart(2,'0')}:${(t%60).toFixed(2).padStart(5,'0')}`});
 vm.runInContext(src.slice(src.indexOf('const LRC_TAG ='),src.indexOf('let lrcFromView =')),c);
 const old='[00:01.00]<00:01.00>春<00:01.50>天\n[00:10.00]<00:10.00>春<00:10.50>天';
 assert.equal(c.lrcMerge('[00:01.00]春天\n[00:12.00]春天',old),'[00:01.00]<00:01.00>春<00:01.50>天\n[00:12.00]<00:12.00>春<00:12.50>天');
 assert.equal(c.lrcMerge('[00:01.00]新文字',old),'[00:01.00]新文字');
 assert.equal(c.lrcMerge('[00:01.00]<00:01.00>春<00:01.80>天',old),'[00:01.00]<00:01.00>春<00:01.80>天');
});
function fixture(){
 const elements=Object.fromEntries(['lrc','align-state','align-cost','ref-lyrics','align','align-local','align-method','align-local-method'].map(id=>['#'+id,{value:id==='ref-lyrics'?'春天':id==='align-method'||id==='align-local-method'?'words':'',disabled:false}]));
 const state={song:{id:'first'},showLyr:true,lines:[{text:'春天',chars:[{t:1},{t:1.43}],autoChars:false}]};let commits=[],distributed=0;
 const c=vm.createContext({S:state,$:s=>elements[s],setLines(){},setLineEnds(){},commitLines:x=>commits.push(x),lineLimit:()=>5,
 distributeChars:()=>{distributed++;return [{t:2},{t:3}]},autoChars(l){l.chars=[{t:2},{t:3}];l.autoChars=true;distributed++},setInterval:()=>1,clearInterval(){},rollNotice(){},store:{set(){}},syncLyrButtons(){},toast(){},usageLine:()=>'',pollJobs(){}});
 vm.runInContext(src.slice(src.indexOf('function afterAlign('),src.indexOf('$("#force-align").onclick')),c);
 return {c,state,e:elements,commits,distributed:()=>distributed};
}
test('precise word times remain exact and server alignment source is not overwritten by a manual save',()=>{
 const f=fixture();f.c.afterAlign('precise','done');assert.equal(f.distributed(),0);assert.equal(f.state.lines[0].chars[1].t,1.43);assert.deepEqual(f.commits,[false]);
 f.state.lines[0].chars=null;f.c.afterAlign('fallback','done');assert.equal(f.state.lines[0].autoChars,true);
 f.state.lines[0].chars=null;f.c.afterAlign('legacy','done',true);assert.equal(f.state.lines[0].autoChars,false);assert.equal(f.commits.at(-1),true);
});
test('AI completion cannot replace the next song and restores both alignment buttons',async()=>{
 const f=fixture();let finish;f.c.api=()=>new Promise(r=>finish=r);
 const pending=f.e['#align'].onclick();assert.equal(f.e['#align-local'].disabled,true);f.state.song={id:'second'};finish({lrc:'old result',usage:{},ratio:1});await pending;
 assert.equal(f.e['#lrc'].value,'');assert.equal(f.e['#align'].disabled,false);assert.equal(f.e['#align-local'].disabled,false);
});
test('local completion rechecks song selection after reloading the lyric metadata',async()=>{
 const f=fixture();f.c.api=async p=>{if(p.endsWith('/local'))return {job:'job'};f.state.song={id:'second'};return {align_ratio:1};};
 f.c.waitJob=async()=>{};f.c.reloadLyrState=async()=>({lrc:'old result'});
 await f.e['#align-local'].onclick();assert.equal(f.e['#lrc'].value,'');assert.equal(f.e['#align-local'].disabled,false);
});
