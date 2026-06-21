#!/usr/bin/env python3
"""app/build.py — terms.json を index.html に埋め込んで生成する"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "terms.json")
OUT  = os.path.join(HERE, "index.html")

with open(DATA, encoding="utf-8") as f:
    terms_json = f.read()

TEMPLATE = r"""<!DOCTYPE html>
<html lang="ja" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>エレクトロニクス用語辞典</title>
<style>
:root{
  --bg:#0e0e0e;--surface:#181818;--surface2:#222;--border:#2e2e2e;
  --text:#d8d8d8;--dim:#666;--accent:#f5a623;--accent2:#a06b10;
  --ok:#4caf50;--ng:#e53935;
  --fj:-apple-system,'Hiragino Kaku Gothic ProN','Meiryo',sans-serif;
  --fm:'Courier New','Consolas',monospace;
}
[data-theme="light"]{
  --bg:#f0ede8;--surface:#fff;--surface2:#e8e4de;--border:#ccc;
  --text:#222;--dim:#888;
}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--text);font-family:var(--fj);
  min-height:100vh;display:flex;flex-direction:column;font-size:15px}

/* ── header ── */
header{background:var(--surface);border-bottom:2px solid var(--accent);
  padding:.6rem 1.2rem;display:flex;align-items:center;justify-content:space-between;
  position:relative}
header::after{content:'';position:absolute;bottom:-2px;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,var(--accent),transparent);opacity:.4}
.logo{font-family:var(--fm);color:var(--accent);font-size:1rem;letter-spacing:.05em}
.logo small{color:var(--dim);font-size:.75rem;margin-left:.5rem}

/* ── nav tabs ── */
nav{background:var(--surface2);border-bottom:1px solid var(--border);
  display:flex;gap:0;overflow-x:auto}
.tab{padding:.65rem 1.2rem;cursor:pointer;border:none;border-bottom:3px solid transparent;
  color:var(--dim);font-size:.875rem;font-family:var(--fj);background:none;
  white-space:nowrap;transition:color .15s,border-color .15s}
.tab:hover{color:var(--text)}
.tab.active{color:var(--accent);border-bottom-color:var(--accent)}
.badge{background:var(--ng);color:#fff;border-radius:9px;padding:.05rem .35rem;
  font-size:.65rem;font-family:var(--fm);margin-left:.3rem;vertical-align:middle}

/* ── main ── */
main{flex:1;padding:1.2rem;max-width:860px;margin:0 auto;width:100%}
.panel{display:none}.panel.active{display:block}

/* ── card ── */
.card{background:var(--surface);border:1px solid var(--border);border-radius:4px;
  padding:1.5rem;min-height:180px;cursor:pointer;transition:border-color .15s;
  position:relative;outline:none}
.card:hover,.card:focus{border-color:var(--accent2)}
.cf{display:block}.cb{display:none}
.card.flipped .cf{display:none}.card.flipped .cb{display:block}
.card-sec{font-family:var(--fm);color:var(--accent);font-size:.7rem;
  letter-spacing:.12em;margin-bottom:.75rem}
.card-exp{line-height:1.85;white-space:pre-wrap}
.ph{color:var(--accent);font-weight:700}
.card-term{font-size:1.4rem;font-weight:700;color:var(--accent);margin-bottom:.3rem}
.card-en{font-family:var(--fm);color:var(--dim);font-size:.875rem;margin-bottom:.75rem}
.card-rel{font-size:.82rem;color:var(--dim);border-top:1px solid var(--border);
  padding-top:.6rem;margin-top:.75rem}
.card-hint{font-family:var(--fm);color:var(--dim);font-size:.72rem;margin-top:1rem}
kbd{background:var(--surface2);border:1px solid var(--border);border-radius:2px;
  padding:.05rem .25rem;font-size:.7rem;font-family:var(--fm)}

/* ── controls ── */
.ctrl{display:flex;gap:.5rem;margin-top:.85rem;flex-wrap:wrap;align-items:center}
.prog{font-family:var(--fm);color:var(--dim);font-size:.78rem;margin-left:auto}

/* ── buttons ── */
.btn{padding:.45rem .9rem;border:1px solid var(--border);background:var(--surface2);
  color:var(--text);border-radius:3px;cursor:pointer;font-family:var(--fj);
  font-size:.85rem;transition:border-color .15s,color .15s}
.btn:hover{border-color:var(--accent);color:var(--accent)}
.btn:disabled{opacity:.35;cursor:not-allowed}
.btn.prim{background:var(--accent);color:#111;border-color:var(--accent);font-weight:700}
.btn.prim:hover{opacity:.85}
.btn.danger{color:var(--ng);border-color:var(--ng)}
.btn.danger:hover{background:var(--ng);color:#fff}

/* ── section grid ── */
.sec-grid{display:flex;flex-wrap:wrap;gap:.4rem;margin-bottom:1rem}
.sec-btn{width:2.4rem;height:2.4rem;border:1px solid var(--border);background:var(--surface2);
  color:var(--text);border-radius:3px;cursor:pointer;font-size:.9rem;
  display:flex;align-items:center;justify-content:center;
  transition:border-color .15s,color .15s,background .15s}
.sec-btn:hover{border-color:var(--accent);color:var(--accent)}
.sec-btn.sel{background:var(--accent);color:#111;border-color:var(--accent);font-weight:700}
.sec-div{width:100%;height:1px;background:var(--border);margin:.2rem 0}

/* ── study section filter bar ── */
.sf{display:flex;flex-wrap:wrap;gap:.3rem;margin-bottom:.75rem;align-items:center}
.ssb{min-width:2.2rem;height:2rem;border:1px solid var(--border);background:var(--surface2);
  color:var(--text);border-radius:3px;cursor:pointer;font-size:.8rem;padding:0 .35rem;
  display:inline-flex;align-items:center;justify-content:center;
  transition:border-color .15s,color .15s,background .15s;white-space:nowrap}
.ssb:hover{border-color:var(--accent);color:var(--accent)}
.ssb.sel{background:var(--accent);color:#111;border-color:var(--accent);font-weight:700}
.sf-div{width:0;height:1.5rem;border-left:1px solid var(--border);margin:0 .15rem}

/* ── test input ── */
.ans-area{display:flex;gap:.5rem;margin-top:.75rem;align-items:center}
.ans-in{flex:1;padding:.55rem .75rem;background:var(--surface2);border:1px solid var(--border);
  border-radius:3px;color:var(--text);font-family:var(--fj);font-size:1rem;
  outline:none;transition:border-color .15s}
.ans-in:focus{border-color:var(--accent)}
.ans-in.ok{border-color:var(--ok);background:rgba(76,175,80,.08)}
.ans-in.ng{border-color:var(--ng);background:rgba(229,57,53,.08)}
.fb{padding:.6rem .9rem;border-radius:3px;margin-top:.6rem;font-size:.9rem;display:none}
.fb.ok{background:rgba(76,175,80,.12);border:1px solid var(--ok);color:var(--ok);display:block}
.fb.ng{background:rgba(229,57,53,.12);border:1px solid var(--ng);color:var(--ng);display:block}

/* ── results ── */
.res{text-align:center;padding:1.5rem 1rem}
.res h2{font-family:var(--fm);color:var(--accent);font-size:2.2rem;margin-bottom:.5rem}
.res-sub{color:var(--dim);margin-bottom:1.2rem}
.w-list{text-align:left;margin-top:1.2rem}
.w-item{background:var(--surface2);border-left:3px solid var(--ng);
  padding:.6rem .9rem;margin-bottom:.4rem;border-radius:0 3px 3px 0}
.w-item .wt{color:var(--accent);font-weight:700}
.w-item .we{font-size:.82rem;color:var(--dim);margin-top:.2rem}

/* ── io area ── */
.io{display:flex;gap:.4rem;flex-wrap:wrap;margin-top:1rem;padding-top:1rem;
  border-top:1px solid var(--border)}

/* ── footer ── */
footer{background:var(--surface);border-top:1px solid var(--border);
  padding:.4rem 1.2rem;display:flex;flex-wrap:wrap;gap:1rem;
  font-family:var(--fm);font-size:.72rem;color:var(--dim)}
footer em{color:var(--accent);font-style:normal}

/* ── toast ── */
.toast{position:fixed;bottom:2.5rem;left:50%;transform:translateX(-50%);
  background:var(--surface);border:1px solid var(--accent);color:var(--accent);
  padding:.4rem 1.2rem;border-radius:3px;font-family:var(--fm);font-size:.8rem;
  z-index:999;opacity:0;transition:opacity .3s;pointer-events:none}
.toast.show{opacity:1}

/* ── theme btn ── */
.thm{background:none;border:1px solid var(--border);color:var(--dim);
  padding:.25rem .55rem;border-radius:3px;cursor:pointer;font-size:.75rem;font-family:var(--fm)}
.thm:hover{border-color:var(--accent);color:var(--accent)}

/* ── label ── */
.lbl{color:var(--dim);font-size:.82rem;margin-bottom:.5rem}

@media(max-width:580px){
  main{padding:.8rem}
  .card{padding:1rem}
  .tab{padding:.55rem .8rem;font-size:.8rem}
}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{transition:none!important}}
</style>
</head>
<body>

<header>
  <div class="logo">ELECTRONICS TERM DRILL <small>// エレクトロニクス用語辞典</small></div>
  <button class="thm" id="thm">DARK</button>
</header>

<nav>
  <button class="tab active" data-p="study">学習</button>
  <button class="tab" data-p="cat">カテゴリテスト</button>
  <button class="tab" data-p="wrong">間違えテスト<span class="badge" id="wBadge" style="display:none">0</span></button>
</nav>

<main>

<!-- ════ 学習モード ════ -->
<div class="panel active" id="panel-study">
  <div class="sf" id="sSecGrid"></div>
  <div class="card" id="sCard" tabindex="0">
    <div class="card-sec" id="sSec"></div>
    <div class="cf">
      <div class="card-exp" id="sFront"></div>
      <div class="card-hint"><kbd>Space</kbd> めくる &nbsp; <kbd>←</kbd><kbd>→</kbd> 移動</div>
    </div>
    <div class="cb">
      <div class="card-term" id="sTerm"></div>
      <div class="card-en"  id="sEn"></div>
      <div class="card-exp" id="sExp"></div>
      <div class="card-rel" id="sRel" style="display:none"></div>
    </div>
  </div>
  <div class="ctrl">
    <button class="btn" id="sPrev">◀ 前</button>
    <button class="btn" id="sFlip">めくる</button>
    <button class="btn" id="sNext">次 ▶</button>
    <button class="btn" id="sTop">↩ 先頭へ</button>
    <div class="prog" id="sProg"></div>
  </div>
  <div class="io">
    <button class="btn" id="expBtn">📤 エクスポート</button>
    <button class="btn" id="impBtn">📥 インポート</button>
    <input type="file" id="impFile" accept=".json" style="display:none">
    <button class="btn danger" id="rstBtn">リセット</button>
  </div>
</div>

<!-- ════ カテゴリテスト ════ -->
<div class="panel" id="panel-cat">
  <div id="cSel">
    <p class="lbl">セクションを選んでテスト開始</p>
    <div class="sec-grid" id="secGrid"></div>
    <button class="btn prim" id="cStart" disabled>テスト開始</button>
  </div>
  <div id="cTest" style="display:none">
    <div class="card-sec" id="cSec"></div>
    <div class="card" style="cursor:default;min-height:120px">
      <div class="card-exp" id="cQ"></div>
    </div>
    <div class="ans-area">
      <input class="ans-in" id="cIn" placeholder="用語名を入力" autocomplete="off" autocorrect="off" spellcheck="false">
      <button class="btn prim" id="cSub">送信</button>
    </div>
    <div class="fb" id="cFb"></div>
    <div class="ctrl">
      <div class="prog" id="cProg"></div>
      <button class="btn prim" id="cNxt" style="display:none">次 ▶</button>
    </div>
  </div>
  <div id="cRes" style="display:none"></div>
</div>

<!-- ════ 間違えテスト ════ -->
<div class="panel" id="panel-wrong">
  <div id="wEmpty" style="text-align:center;padding:3rem 1rem;color:var(--dim)">
    <div style="font-size:2.5rem;margin-bottom:.75rem">✓</div>
    <p>間違えDBが空です</p>
    <p style="font-size:.82rem;margin-top:.4rem">カテゴリテストで間違えた用語がここに蓄積されます</p>
  </div>
  <div id="wTest" style="display:none">
    <div class="card-sec" id="wSec"></div>
    <div class="card" style="cursor:default;min-height:120px">
      <div class="card-exp" id="wQ"></div>
    </div>
    <div class="ans-area">
      <input class="ans-in" id="wIn" placeholder="用語名を入力" autocomplete="off" autocorrect="off" spellcheck="false">
      <button class="btn prim" id="wSub">送信</button>
    </div>
    <div class="fb" id="wFb"></div>
    <div class="ctrl">
      <div class="prog" id="wProg"></div>
      <button class="btn prim" id="wNxt" style="display:none">次 ▶</button>
    </div>
    <div style="margin-top:.75rem">
      <button class="btn" id="wNew">↺ 別の10問</button>
    </div>
  </div>
  <div id="wRes" style="display:none"></div>
</div>

</main>

<footer>
  総語数:<em id="fTotal">0</em> &nbsp;
  出題対象:<em id="fQuiz">0</em> &nbsp;
  間違えDB:<em id="fWrong">0</em>語 &nbsp;
  学習位置:<em id="fPos">0</em>/<em id="fTotal2">0</em>
</footer>
<div class="toast" id="toast"></div>

<script>
// ══════════════════════════════════
//  DATA  (generated by build.py)
// ══════════════════════════════════
const TERMS = __TERMS_JSON__;

// ══════════════════════════════════
//  SECTIONS
// ══════════════════════════════════
const secMap = {};
TERMS.forEach(t => { (secMap[t.section] = secMap[t.section]||[]).push(t); });
const allSecs = Object.keys(secMap);
const SECS_KANA  = allSecs.filter(s => !/^[A-Z]$/.test(s));
const SECS_ALPHA = allSecs.filter(s =>  /^[A-Z]$/.test(s)).sort();

// ══════════════════════════════════
//  STATE & PERSISTENCE
// ══════════════════════════════════
const KEY = 'cq-term-v1';
const state = { studyIdx: 0, studySec: null, wrongDB: {} };

function save() {
  localStorage.setItem(KEY, JSON.stringify({ studyIdx: state.studyIdx, studySec: state.studySec, wrongDB: state.wrongDB }));
  updateStats();
}
function load() {
  try {
    const d = JSON.parse(localStorage.getItem(KEY)||'{}');
    if (d.studyIdx != null) state.studyIdx = d.studyIdx;
    if (d.studySec != null) state.studySec = d.studySec;
    if (d.wrongDB)  state.wrongDB = d.wrongDB;
  } catch(e){}
}

// ══════════════════════════════════
//  HELPERS
// ══════════════════════════════════
function normAns(s){ return s.trim().replace(/ー/g,''); }
function checkAns(input, term){ return normAns(input) === normAns(term); }
function fmtMasked(t){ return t.replace(/［　？　］/g,'<span class="ph">［　？　］</span>'); }
function shuffle(a){ const b=[...a]; for(let i=b.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[b[i],b[j]]=[b[j],b[i]];} return b; }
function toast(msg){ const el=document.getElementById('toast'); el.textContent=msg; el.classList.add('show'); setTimeout(()=>el.classList.remove('show'),2400); }

// ══════════════════════════════════
//  STUDY MODE
// ══════════════════════════════════
const sCard = document.getElementById('sCard');

function getStudyList(){
  return state.studySec ? TERMS.filter(t=>t.section===state.studySec) : TERMS;
}

function renderStudy(){
  const list=getStudyList();
  if(!list.length) return;
  if(state.studyIdx>=list.length) state.studyIdx=0;
  const t=list[state.studyIdx];
  sCard.classList.remove('flipped');
  document.getElementById('sSec').textContent = `[ ${t.section} ]  #${t.id+1}`;
  document.getElementById('sFront').innerHTML = fmtMasked(t.masked||t.explanation||'（解説なし）');
  document.getElementById('sTerm').textContent = t.term;
  document.getElementById('sEn').textContent   = t.english||'';
  document.getElementById('sExp').innerHTML    = t.explanation ? fmtMasked(t.explanation) : '';
  const rel = document.getElementById('sRel');
  if(t.related && t.related.length){
    rel.innerHTML = t.related.map(r=>`<b>[${r.type}]</b> ${r.term}`).join(' &ensp; ');
    rel.style.display='block';
  } else { rel.style.display='none'; }
  const label = state.studySec ? `[${state.studySec}] ` : '';
  document.getElementById('sProg').textContent = `${label}${state.studyIdx+1} / ${list.length}`;
  updateStats();
}

sCard.addEventListener('click', ()=>sCard.classList.toggle('flipped'));
sCard.addEventListener('keydown', e=>{ if(e.key===' '){ e.preventDefault(); sCard.classList.toggle('flipped'); }});
document.getElementById('sFlip').addEventListener('click', ()=>sCard.classList.toggle('flipped'));
document.getElementById('sPrev').addEventListener('click', ()=>{ state.studyIdx=Math.max(0,state.studyIdx-1); save(); renderStudy(); });
document.getElementById('sNext').addEventListener('click', ()=>{ const l=getStudyList(); state.studyIdx=Math.min(l.length-1,state.studyIdx+1); save(); renderStudy(); });
document.getElementById('sTop').addEventListener('click', ()=>{ state.studyIdx=0; save(); renderStudy(); toast('先頭に戻りました'); });

// ══════════════════════════════════
//  STUDY SECTION FILTER
// ══════════════════════════════════
function buildStudySecGrid(){
  const g=document.getElementById('sSecGrid');
  g.innerHTML='';
  const all=document.createElement('button');
  all.className='ssb'; all.textContent='すべて'; all.dataset.s='';
  all.addEventListener('click',()=>pickStudySec(null));
  g.appendChild(all);
  const d1=document.createElement('span'); d1.className='sf-div'; g.appendChild(d1);
  SECS_KANA.forEach(s=>g.appendChild(makeSSB(s)));
  const d2=document.createElement('span'); d2.className='sf-div'; g.appendChild(d2);
  SECS_ALPHA.forEach(s=>g.appendChild(makeSSB(s)));
  syncStudySecBtns();
}

function makeSSB(s){
  const b=document.createElement('button');
  b.className='ssb'; b.textContent=s; b.dataset.s=s;
  b.title=`${s}（${(secMap[s]||[]).length}語）`;
  b.addEventListener('click',()=>pickStudySec(s));
  return b;
}

function pickStudySec(s){
  state.studySec=s||null;
  state.studyIdx=0;
  syncStudySecBtns();
  save();
  renderStudy();
  const label=s?`[ ${s} ] ${(secMap[s]||[]).length}語`:'全 '+TERMS.length+'語';
  toast(label);
}

function syncStudySecBtns(){
  const cur=state.studySec||'';
  document.querySelectorAll('#sSecGrid .ssb').forEach(b=>b.classList.toggle('sel',b.dataset.s===cur));
}

// ══════════════════════════════════
//  SECTION GRID (category test)
// ══════════════════════════════════
let selSec = null;

function buildSecGrid(){
  const g = document.getElementById('secGrid');
  g.innerHTML='';
  SECS_KANA.forEach(s => g.appendChild(makeSecBtn(s)));
  const div=document.createElement('div'); div.className='sec-div'; g.appendChild(div);
  SECS_ALPHA.forEach(s => g.appendChild(makeSecBtn(s)));
}

function makeSecBtn(s){
  const b=document.createElement('button');
  b.className='sec-btn'; b.textContent=s; b.dataset.s=s;
  const n=(secMap[s]||[]).filter(t=>t.has_explanation).length;
  b.title=`${s}（${n}語）`;
  b.addEventListener('click',()=>pickSec(s));
  return b;
}

function pickSec(s){
  selSec=s;
  document.querySelectorAll('.sec-btn').forEach(b=>b.classList.toggle('sel',b.dataset.s===s));
  const n=(secMap[s]||[]).filter(t=>t.has_explanation).length;
  const btn=document.getElementById('cStart');
  btn.disabled=n===0;
  btn.textContent=`テスト開始（${n}語）`;
}

// ══════════════════════════════════
//  CATEGORY TEST
// ══════════════════════════════════
let cSt={queue:[],idx:0,results:[],done:false};

document.getElementById('cStart').addEventListener('click',startCat);

function startCat(){
  const terms=shuffle((secMap[selSec]||[]).filter(t=>t.has_explanation));
  cSt={queue:terms,idx:0,results:[],done:false};
  show('cSel',false); show('cRes',false); show('cTest',true);
  renderCatQ();
}

function renderCatQ(){
  const t=cSt.queue[cSt.idx];
  document.getElementById('cSec').textContent=`[ ${t.section} ]  ${cSt.idx+1}/${cSt.queue.length}`;
  document.getElementById('cQ').innerHTML=fmtMasked(t.masked||t.explanation);
  document.getElementById('cProg').textContent=`${cSt.idx+1} / ${cSt.queue.length}`;
  const inp=document.getElementById('cIn');
  inp.value=''; inp.className='ans-in'; inp.disabled=false; inp.focus();
  setFb('cFb','');
  showEl('cSub',true); showEl('cNxt',false);
  cSt.done=false;
}

function submitCat(){
  if(cSt.done) return;
  const t=cSt.queue[cSt.idx];
  const inp=document.getElementById('cIn');
  if(!inp.value.trim()) return;
  const ok=checkAns(inp.value,t.term);
  cSt.done=true; cSt.results.push({t,ok});
  inp.disabled=true; inp.className='ans-in '+(ok?'ok':'ng');
  if(ok){
    setFb('cFb','ok','✓ 正解！');
  } else {
    setFb('cFb','ng',`✗ 不正解 &nbsp; 正解：<strong>${t.term}</strong>${t.english?` <span style="font-size:.85em;opacity:.7">(${t.english})</span>`:''}`);
    state.wrongDB[t.id]=0;  // add/reset in wrong DB
    save();
  }
  showEl('cSub',false); showEl('cNxt',true);
}

document.getElementById('cSub').addEventListener('click',submitCat);
document.getElementById('cIn').addEventListener('keydown',e=>{
  if(e.key==='Enter'){ cSt.done ? nextCat() : submitCat(); }
});
document.getElementById('cNxt').addEventListener('click',nextCat);

function nextCat(){
  cSt.idx++;
  if(cSt.idx>=cSt.queue.length) showCatRes();
  else renderCatQ();
}

function showCatRes(){
  show('cTest',false);
  const ok=cSt.results.filter(r=>r.ok).length, total=cSt.results.length;
  const wrongs=cSt.results.filter(r=>!r.ok);
  document.getElementById('cRes').style.display='block';
  document.getElementById('cRes').innerHTML=`
  <div class="res">
    <h2>${ok} / ${total}</h2>
    <div class="res-sub">正答率 ${Math.round(ok/total*100)}%${wrongs.length?' &nbsp; 間違えDB +'+wrongs.length+'語':''}</div>
    <div style="display:flex;gap:.5rem;justify-content:center;flex-wrap:wrap">
      <button class="btn prim" onclick="resetCat()">セクション選択へ戻る</button>
      ${wrongs.length?`<button class="btn" onclick="retryCat()">間違え${wrongs.length}語を再挑戦</button>`:''}
    </div>
    ${wrongs.length?`<div class="w-list"><p class="lbl" style="margin-top:1rem">間違えた用語：</p>${
      wrongs.map(r=>`<div class="w-item"><div class="wt">${r.t.term}${r.t.english?` <span style="font-weight:400;font-size:.85em;opacity:.6">(${r.t.english})</span>`:''}</div><div class="we">${(r.t.explanation||'').slice(0,80)}…</div></div>`).join('')
    }</div>`:'<p style="color:var(--ok);margin-top:.75rem">全問正解！</p>'}
  </div>`;
}

function resetCat(){ show('cRes',false); show('cTest',false); show('cSel',true); }
function retryCat(){
  const wrongs=cSt.results.filter(r=>!r.ok).map(r=>r.t);
  cSt={queue:shuffle(wrongs),idx:0,results:[],done:false};
  show('cRes',false); show('cTest',true);
  renderCatQ();
}

// ══════════════════════════════════
//  WRONG DB TEST
// ══════════════════════════════════
let wSt={queue:[],idx:0,results:[],done:false};

function refreshWrongPanel(){
  const ids=Object.keys(state.wrongDB);
  const badge=document.getElementById('wBadge');
  badge.textContent=ids.length; badge.style.display=ids.length?'':'none';
  if(!document.getElementById('panel-wrong').classList.contains('active')) return;
  if(!ids.length){
    show('wEmpty',true); show('wTest',false); show('wRes',false);
  } else {
    show('wEmpty',false);
    if(!wSt.queue.length) startWrong();
  }
}

function startWrong(){
  const ids=Object.keys(state.wrongDB).map(Number);
  const pool=TERMS.filter(t=>ids.includes(t.id)&&t.has_explanation);
  wSt={queue:shuffle(pool).slice(0,10),idx:0,results:[],done:false};
  show('wRes',false); show('wTest',true);
  renderWrongQ();
}

function renderWrongQ(){
  const t=wSt.queue[wSt.idx];
  const c=state.wrongDB[t.id]||0;
  document.getElementById('wSec').textContent=`[ ${t.section} ]  間違えDB残り${Object.keys(state.wrongDB).length}語 ｜ 連続正解 ${c}/2`;
  document.getElementById('wQ').innerHTML=fmtMasked(t.masked||t.explanation);
  document.getElementById('wProg').textContent=`${wSt.idx+1} / ${wSt.queue.length}`;
  const inp=document.getElementById('wIn');
  inp.value=''; inp.className='ans-in'; inp.disabled=false; inp.focus();
  setFb('wFb','');
  showEl('wSub',true); showEl('wNxt',false);
  wSt.done=false;
}

function submitWrong(){
  if(wSt.done) return;
  const t=wSt.queue[wSt.idx];
  const inp=document.getElementById('wIn');
  if(!inp.value.trim()) return;
  const ok=checkAns(inp.value,t.term);
  wSt.done=true; wSt.results.push({t,ok});
  inp.disabled=true; inp.className='ans-in '+(ok?'ok':'ng');
  if(ok){
    const nxt=(state.wrongDB[t.id]||0)+1;
    if(nxt>=2){
      delete state.wrongDB[t.id];
      setFb('wFb','ok','✓ 正解！（2回連続正解 → 間違えDBから削除）');
    } else {
      state.wrongDB[t.id]=nxt;
      setFb('wFb','ok',`✓ 正解！（連続正解 ${nxt}/2）`);
    }
  } else {
    state.wrongDB[t.id]=0;
    setFb('wFb','ng',`✗ 不正解 &nbsp; 正解：<strong>${t.term}</strong>${t.english?` <span style="font-size:.85em;opacity:.7">(${t.english})</span>`:''}`);
  }
  save();
  showEl('wSub',false); showEl('wNxt',true);
  refreshWrongPanel();
}

document.getElementById('wSub').addEventListener('click',submitWrong);
document.getElementById('wIn').addEventListener('keydown',e=>{
  if(e.key==='Enter'){ wSt.done ? nextWrong() : submitWrong(); }
});
document.getElementById('wNxt').addEventListener('click',nextWrong);
document.getElementById('wNew').addEventListener('click',()=>{ wSt.queue=[]; startWrong(); });

function nextWrong(){
  wSt.idx++;
  if(wSt.idx>=wSt.queue.length) showWrongRes();
  else renderWrongQ();
}

function showWrongRes(){
  show('wTest',false);
  const ok=wSt.results.filter(r=>r.ok).length, total=wSt.results.length;
  const rem=Object.keys(state.wrongDB).length;
  document.getElementById('wRes').style.display='block';
  document.getElementById('wRes').innerHTML=`
  <div class="res">
    <h2>${ok} / ${total}</h2>
    <div class="res-sub">正答率 ${Math.round(ok/total*100)}% &nbsp; 間違えDB残り: ${rem}語</div>
    <div style="display:flex;gap:.5rem;justify-content:center;flex-wrap:wrap">
      ${rem?`<button class="btn prim" onclick="wSt.queue=[];startWrong()">もう10問</button>`:''}
      <button class="btn" onclick="wSt.queue=[];refreshWrongPanel()">最初から</button>
    </div>
    ${rem===0?'<p style="color:var(--ok);margin-top:.75rem">🎉 間違えDBが空になりました！</p>':''}
  </div>`;
}

// ══════════════════════════════════
//  TABS
// ══════════════════════════════════
document.querySelectorAll('.tab').forEach(tab=>{
  tab.addEventListener('click',()=>{
    document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p=>p.classList.remove('active'));
    tab.classList.add('active');
    document.getElementById('panel-'+tab.dataset.p).classList.add('active');
    if(tab.dataset.p==='wrong') refreshWrongPanel();
  });
});

// ══════════════════════════════════
//  KEYBOARD
// ══════════════════════════════════
document.addEventListener('keydown',e=>{
  const focus=document.activeElement;
  if(focus && (focus.tagName==='INPUT'||focus.tagName==='BUTTON'||focus.tagName==='TEXTAREA')) return;
  const mode=document.querySelector('.tab.active')?.dataset.p;
  if(mode==='study'){
    if(e.key==='ArrowLeft')  document.getElementById('sPrev').click();
    if(e.key==='ArrowRight') document.getElementById('sNext').click();
    if(e.key===' '){ e.preventDefault(); sCard.classList.toggle('flipped'); }
  }
});

// ══════════════════════════════════
//  THEME
// ══════════════════════════════════
let darkMode=true;
document.getElementById('thm').addEventListener('click',()=>{
  darkMode=!darkMode;
  document.documentElement.setAttribute('data-theme',darkMode?'dark':'light');
  document.getElementById('thm').textContent=darkMode?'DARK':'LIGHT';
});

// ══════════════════════════════════
//  EXPORT / IMPORT / RESET
// ══════════════════════════════════
document.getElementById('expBtn').addEventListener('click',()=>{
  const d=JSON.stringify({studyIdx:state.studyIdx,wrongDB:state.wrongDB,exportedAt:new Date().toISOString()},null,2);
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([d],{type:'application/json'}));
  a.download=`cq-drill-${new Date().toISOString().slice(0,10)}.json`;
  a.click(); toast('エクスポートしました');
});
document.getElementById('impBtn').addEventListener('click',()=>document.getElementById('impFile').click());
document.getElementById('impFile').addEventListener('change',e=>{
  const f=e.target.files[0]; if(!f) return;
  const r=new FileReader();
  r.onload=ev=>{
    try{
      const d=JSON.parse(ev.target.result);
      if(d.studyIdx!=null) state.studyIdx=d.studyIdx;
      if(d.wrongDB) state.wrongDB=d.wrongDB;
      save(); renderStudy(); refreshWrongPanel(); toast('インポートしました');
    }catch{ toast('インポート失敗'); }
  };
  r.readAsText(f); e.target.value='';
});
document.getElementById('rstBtn').addEventListener('click',()=>{
  if(!confirm('進捗をリセットしますか？（学習位置・間違えDB）')) return;
  state.studyIdx=0; state.wrongDB={};
  save(); renderStudy(); wSt.queue=[]; refreshWrongPanel(); toast('リセットしました');
});

// ══════════════════════════════════
//  STATS
// ══════════════════════════════════
function updateStats(){
  document.getElementById('fTotal').textContent=TERMS.length;
  document.getElementById('fQuiz').textContent=TERMS.filter(t=>t.has_explanation).length;
  const wc=Object.keys(state.wrongDB).length;
  document.getElementById('fWrong').textContent=wc;
  const list=getStudyList();
  document.getElementById('fPos').textContent=(state.studyIdx+1)+(state.studySec?`[${state.studySec}]`:'');
  document.getElementById('fTotal2').textContent=list.length;
  const badge=document.getElementById('wBadge');
  badge.textContent=wc; badge.style.display=wc?'':'none';
}

// ══════════════════════════════════
//  UTIL
// ══════════════════════════════════
function show(id,v){ document.getElementById(id).style.display=v?'block':'none'; }
function showEl(id,v){ document.getElementById(id).style.display=v?'':'none'; }
function setFb(id,cls,html=''){
  const el=document.getElementById(id);
  el.className='fb'+(cls?' '+cls:'');
  el.innerHTML=html;
}

// ══════════════════════════════════
//  INIT
// ══════════════════════════════════
load();
buildSecGrid();
buildStudySecGrid();
syncStudySecBtns();
renderStudy();
updateStats();
</script>
</body>
</html>
"""

html = TEMPLATE.replace('__TERMS_JSON__', terms_json)

with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)

size_kb = os.path.getsize(OUT) / 1024
print(f"生成完了: {OUT}")
print(f"ファイルサイズ: {size_kb:.0f} KB ({size_kb/1024:.1f} MB)")
