const test = require('node:test'), assert = require('node:assert/strict');
const fs = require('node:fs'), vm = require('node:vm');
const source = fs.readFileSync('static/app.js', 'utf8');
test('Roman input converts to hiragana and editable ruby retains occurrence keys', () => {
  const c = vm.createContext({S: {lines: [{text:'風'}]}, store:{get:(k,d)=>d}});
  vm.runInContext(source.slice(source.indexOf('const FURI ='), source.indexOf('/* 1.6.5：正在唱的那句')), c);
  assert.equal(c.roma2hira('kaze'), 'かぜ'); assert.equal(c.roma2hira('ashita'), 'あした');
  vm.runInContext('S.furiOn=true;S.kanaMode="romaji";FURI.map.set("風",[{p:[["風","ふう"]]}]);', c);
  const html = c.furiHTML('風', 0); assert.match(html, /data-parts=/); assert.ok(html.includes('風␟0␟0'));
});
test('common volume mode preserves old per-song values and per-song mode still saves them', () => {
  const saved = {'song:song235':{vol:{lead:.2}}}; const state={song:{id:'song235'},vol:{lead:.8},key:2,speed:1,songVolumes:false};
  const c = vm.createContext({S:state,store:{get:(k,d)=>saved[k]||d,set:(k,v)=>saved[k]=v}});
  const start=source.indexOf('function saveSongPrefs()'),end=source.indexOf('/* 混音 */',start);
  vm.runInContext(source.slice(start,end),c);c.saveSongPrefs();
  assert.equal(saved['song:song235'].vol.lead,.2);assert.equal(saved.lastVol.lead,.8);
  state.songVolumes=true;c.saveSongPrefs();assert.equal(saved['song:song235'].vol.lead,.8);
});
test('moving lyrics pushes adjacent lines by the same amount and preserves character timing', () => {
  const state={lines:[{t:1,text:'一',chars:[{t:1}]},{t:3,text:'二',chars:[{t:3}]},{t:7,text:'三',chars:[{t:7}]}]};
  const c=vm.createContext({S:state,toast(){},setLineEnds(){},commitLines(){},$:()=>({dataset:{}})});
  const start=source.indexOf('function moveLineTo('),end=source.indexOf('function shiftFrom(',start);
  vm.runInContext(source.slice(start,end),c);c.shiftLine(state.lines[0],4);
  assert.equal(state.lines[1].t,6);assert.equal(state.lines[1].chars[0].t,6);assert.equal(state.lines[2].t,7);
});
