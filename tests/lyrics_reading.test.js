const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs'), vm = require('node:vm');
const source = fs.readFileSync('static/app.js', 'utf8');
function readings() {
  const context = vm.createContext({S: {lines: [{text: '明日へ'}, {text: '明日へ'}]},
    store: {get: (key, fallback) => fallback}});
  vm.runInContext(source.slice(source.indexOf('const FURI ='), source.indexOf('/* 1.6.5：正在唱的那句')), context);
  vm.runInContext('S.furiOn=true; S.kanaMode="hira"; FURI.map.set("明日へ", [{p:[["明日","あした"],["へ","へ"]]}]);', context);
  return context;
}
test('per-occurrence kana and whole-song readings remain distinct in repeated verses', () => {
  const c = readings();
  c.S.kanaFix['明日'] = 'みょうにち';
  c.S.kanaAt['明日へ␟1␟0'] = 'あす';
  assert.equal(c.kanaSegs('明日へ', 0)[0][1], 'みょうにち');
  assert.equal(c.kanaSegs('明日へ', 1)[0][1], 'あす');
  assert.match(c.furiHTML('明日へ', 1), /data-k="明日へ␟1␟0"/);
  c.S.kanaMode = 'romaji';
  assert.ok(c.kanaSegs('明日へ', 0)[0][1].startsWith('myounichi'));
  assert.ok(c.kanaSegs('明日へ', 1)[0][1].startsWith('asu'));
  delete c.S.kanaAt['明日へ␟1␟0'];
  assert.ok(c.kanaSegs('明日へ', 1)[0][1].startsWith('myounichi'));
});
test('lyric node cache refreshes for occurrence-specific edits and repeated lines', () => {
  const c = readings(), node = {};
  c.setLyrNode(node, '明日へ', 0); const first = node.innerHTML;
  c.S.kanaAt['明日へ␟1␟0'] = 'あす';
  c.setLyrNode(node, '明日へ', 1);
  assert.notEqual(node.innerHTML, first); assert.ok(node.innerHTML.includes('あす'));
  c.setLyrNode(node, '明日へ', 0); assert.equal(node.innerHTML, first);
});
test('numpad lyric alignment obeys the toggle, modifiers, typing and current view', () => {
  let handler; const aligned = [], state = {numLyr: true}; const view = {hidden: false};
  const doc = {activeElement: {tagName: 'BODY'}, addEventListener: (name, fn) => handler = fn};
  const end = source.indexOf('/* ------------------------------------------------------------ 設定 */');
  const start = source.lastIndexOf('document.addEventListener("keydown", e => {', end);
  vm.runInNewContext(source.slice(start, end), {document: doc, S: state, $: () => view,
    liveAdjust: which => aligned.push(which),charAdjust:()=>aligned.push('char')});
  let prevented = 0;
  const key = (code, extra = {}) => handler({code, preventDefault: () => prevented++, ...extra});
  for (const code of ['Numpad1', 'Numpad2', 'Numpad3']) key(code);
  assert.deepEqual(aligned, ['prev', 'cur', 'next']); assert.equal(prevented, 3);
  key('Numpad5'); assert.equal(aligned.at(-1),'char');
  state.numLyr = false; key('Numpad2'); state.numLyr = true;
  for (const modifier of ['ctrlKey', 'altKey', 'metaKey']) key('Numpad2', {[modifier]: true});
  doc.activeElement.tagName = 'INPUT'; key('Numpad2'); doc.activeElement.tagName = 'BODY';
  view.hidden = true; key('Numpad2');
  assert.equal(aligned.length, 4);
});
