#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bundle the 4 STEM-subject question bank into quiz/stem.html."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK = json.loads((ROOT / "src/stem-quiz/data/bank.json").read_text(encoding="utf-8"))

HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>理工科题库 · 概率论 / 数据结构 / 计组 / 数电</title>
<meta name="description" content="北京林业大学期末考试、转专业考试复习：概率论、数据结构、计算机组成原理、数字电子技术 462 道分章刷题">
<style>
:root{--ink:#111;--paper:#fff;--hair:#d9d9d9;--mid:#6b6b6b;--soft:#f5f5f5;--bad:#b00020;--ok:#0b5d3b;
--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;line-height:1.65;font-size:15px}
.wrap{max-width:860px;margin:0 auto;padding:0 18px}
header.top{border-bottom:1px solid var(--ink);position:sticky;top:0;background:var(--paper);z-index:5}
.topin{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding-top:10px;padding-bottom:10px}
.home-link{font-family:var(--mono);font-size:11px;letter-spacing:.03em;text-decoration:none;color:var(--mid);
border:1px solid var(--hair);padding:4px 8px;white-space:nowrap}
.home-link:hover{color:var(--ink);border-color:var(--ink)}
.brand{font-weight:700;font-size:17px;letter-spacing:.04em;text-decoration:none;color:var(--ink);margin-right:auto}
.brand span{font-weight:400;color:var(--mid);font-size:13px;margin-left:6px}
.subtabs{display:flex;gap:0;border-bottom:1px solid var(--hair);overflow-x:auto}
.subtab{border:0;background:none;padding:11px 16px;font-size:14px;cursor:pointer;color:var(--mid);
border-bottom:2px solid transparent;white-space:nowrap;font-family:inherit}
.subtab.on{color:var(--ink);border-bottom-color:var(--ink);font-weight:700}
.subtab b{font-family:var(--mono);font-size:11px;font-weight:400;margin-left:4px;color:var(--mid)}
main{padding:22px 0 80px}
.modes{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:14px}
.btn{border:1px solid var(--ink);background:var(--paper);color:var(--ink);padding:7px 13px;cursor:pointer;
font-size:13px;font-family:inherit;border-radius:2px}
.btn:hover{background:var(--soft)}
.btn.on{background:var(--ink);color:var(--paper)}
.btn:disabled{opacity:.35;cursor:default}
.btn.ghost{border-color:var(--hair);color:var(--mid)}
.filters{display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding:12px;border:1px solid var(--hair);margin-bottom:16px}
.filters label{font-size:12px;color:var(--mid)}
select{font-family:inherit;font-size:13px;padding:5px 7px;border:1px solid var(--hair);background:var(--paper);color:var(--ink)}
.meta{font-family:var(--mono);font-size:11px;color:var(--mid);letter-spacing:.02em;display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
.chip{border:1px solid var(--hair);padding:1px 7px;font-size:11px;color:var(--mid)}
.card{border:1px solid var(--ink);padding:20px 22px;margin-bottom:14px}
.q{font-size:16px;line-height:1.75;white-space:pre-wrap;margin:0 0 16px;word-break:break-word}
.opts{display:grid;gap:8px}
.opt{display:flex;gap:10px;align-items:flex-start;border:1px solid var(--hair);padding:9px 12px;cursor:pointer;
background:var(--paper);text-align:left;font-family:inherit;font-size:14px;line-height:1.6;color:var(--ink)}
.opt:hover{border-color:var(--ink)}
.opt .k{font-family:var(--mono);font-weight:700;min-width:18px}
.opt.sel{border-color:var(--ink);background:var(--soft)}
.opt.right{border-color:var(--ok);background:#f0f8f4}
.opt.wrong{border-color:var(--bad);background:#fdf2f4}
.fb{margin-top:14px;padding:11px 13px;border-left:3px solid var(--ink);background:var(--soft);font-size:13.5px}
.fb b{font-family:var(--mono);font-size:12px;letter-spacing:.05em}
.fb .bad{color:var(--bad)}.fb .ok{color:var(--ok)}
.ans{white-space:pre-wrap;font-size:14px;line-height:1.75;margin-top:6px}
.acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px;align-items:center}
.nav{display:flex;gap:8px;justify-content:space-between;align-items:center;margin-top:12px;font-family:var(--mono);font-size:12px;color:var(--mid)}
.hint{font-size:12px;color:var(--mid);margin:6px 0 16px}
.stats{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px;margin:16px 0}
.stat{border:1px solid var(--hair);padding:14px}
.stat h3{margin:0 0 8px;font-size:14px}
.stat .n{font-family:var(--mono);font-size:22px;font-weight:700}
.stat p{margin:4px 0;font-size:12px;color:var(--mid)}
.wrong-item{border:1px solid var(--hair);padding:12px 14px;margin-bottom:8px;display:flex;gap:10px;justify-content:space-between;align-items:flex-start}
.wrong-item .t{flex:1;cursor:pointer;font-size:14px}
.wrong-item .t:hover{text-decoration:underline}
.paper-pick{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px}
footer.foot{border-top:1px solid var(--hair);padding:18px 0;font-size:12px;color:var(--mid);
display:flex;gap:16px;flex-wrap:wrap;justify-content:space-between}
@media(max-width:560px){
  .topin{padding:8px 18px 0}
  .home-link{display:inline-block;min-height:32px;padding:6px 8px}
  .brand{display:block;width:100%;margin:2px 0 0}
  .btn{min-height:34px;padding:7px 11px}
  .subtab{padding:11px 13px}
  select{min-height:34px}
  .card{padding:14px}.q{font-size:15px}
  .opt{padding:11px 12px}
}
</style>
</head>
<body>
<header class="top"><div class="wrap topin">
<a class="home-link" href="../index.html">资料下载</a>
<a class="home-link" href="xi.html">习概刷题</a>
<a class="home-link" href="mao.html">毛概刷题</a>
<a class="home-link" href="../ebbinghaus/index.html">艾宾浩斯复习</a>
<a class="brand" href="#/">理工科<span>题库</span></a>
</div></header>
<div class="subtabs" id="subtabs"></div>
<main class="wrap" id="app"></main>
<footer class="wrap foot"><span>概率论 · 数据结构 · 计算机组成原理 · 数字电子技术　共 462 题</span><span>进度只存在本机浏览器</span></footer>
<script>
window.BANK = __BANK__;
</script>
<script>
(function(){
  var BANK = window.BANK;
  var SUBS = ['概率论','数据结构','计算机组成原理','数字电子技术'];
  var KEY = 'bfu_stem_quiz_v1';
  var st = {};
  try{ st = JSON.parse(localStorage.getItem(KEY)||'{}'); }catch(e){ st={}; }
  if(!st.done) st.done={}; if(!st.wrong) st.wrong={}; if(!st.ok) st.ok={};
  function save(){ try{ localStorage.setItem(KEY, JSON.stringify(st)); }catch(e){} }
  var S = {sub:SUBS[0], mode:'chapter', topic:'', type:'', paper:'', shuffle:false,
           list:[], idx:0, chosen:null, revealed:false, paperNo:'一', wrongPick:null};
  var TYPES = {single:'单选题',tf:'判断题',fill:'填空题',short:'简答题',solve:'计算/应用题'};
  function esc(s){ return String(s==null?'':s).replace(/[&<>"']/g,function(c){
    return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];}); }
  function qid(q){ return [q.sub,q.paper,q.sec,q.n].join('|'); }
  function bySub(s){ return BANK.filter(function(q){return q.sub===s;}); }
  function topics(s){ var m={}; bySub(s).forEach(function(q){m[q.topic]=1;}); return Object.keys(m); }
  function rebuild(){
    var arr = bySub(S.sub);
    if(S.mode==='wrong'){
      arr = arr.filter(function(q){ return st.wrong[qid(q)]; });
    } else if(S.mode==='paper'){
      arr = arr.filter(function(q){ return q.paper===S.paperNo; });
    } else {
      if(S.topic) arr=arr.filter(function(q){return q.topic===S.topic;});
      if(S.type) arr=arr.filter(function(q){return q.type===S.type;});
      if(S.paper) arr=arr.filter(function(q){return q.paper===S.paper;});
      if(S.shuffle){
        arr = arr.slice();
        for(var i=arr.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=arr[i];arr[i]=arr[j];arr[j]=t;}
      }
    }
    S.list=arr; S.idx=0; S.chosen=null; S.revealed=false;
  }
  function markWrong(q, bad){
    var id=qid(q);
    if(bad){ st.wrong[id]=1; delete st.ok[id]; }
    else { delete st.wrong[id]; st.ok[id]=1; }
    save();
  }
  function renderTabs(){
    document.getElementById('subtabs').innerHTML = SUBS.map(function(s){
      return '<button class="subtab'+(S.sub===s?' on':'')+'" data-sub="'+s+'">'+s+'<b>'+bySub(s).length+'</b></button>';
    }).join('');
  }
  function render(){
    renderTabs();
    var app=document.getElementById('app');
    var head='<div class="modes">'+
      [['chapter','章节练习'],['paper','套卷实战'],['wrong','错题本'],['stats','统计']].map(function(m){
        return '<button class="btn'+(S.mode===m[0]?' on':'')+'" data-mode="'+m[0]+'">'+m[1]+'</button>';
      }).join('')+'</div>';
    if(S.mode==='stats'){
      var rows=SUBS.map(function(s){
        var a=bySub(s), d=0,o=0,w=0;
        a.forEach(function(q){var id=qid(q); if(st.done[id])d++; if(st.wrong[id])w++; if(st.ok[id])o++;});
        var obj=a.filter(function(q){return q.type==='single'||q.type==='tf';});
        var right=obj.filter(function(q){return st.ok[qid(q)];}).length;
        return '<div class="stat"><h3>'+s+'</h3><div class="n">'+d+' / '+a.length+'</div>'+
          '<p>已练题数 · 客观题正确 '+right+'/'+obj.length+'</p><p>错题待复习 '+w+'</p></div>';
      }).join('');
      app.innerHTML=head+'<div class="stats">'+rows+'</div>'+
        '<p class="hint">题目来自本资料站 5 套模拟卷的题干与标准答案解析；答题记录只存本机浏览器。</p>'+
        '<button class="btn ghost" id="reset">清空本机做题记录</button>';
      return;
    }
    if(S.mode==='paper'){
      head+='<div class="paper-pick">'+['一','二','三','四','五'].map(function(cn){
        return '<button class="btn'+(S.paperNo===cn?' on':'')+'" data-paper="'+cn+'">模拟卷'+cn+'</button>';
      }).join('')+'</div>';
    } else if(S.mode==='chapter'){
      head+='<div class="filters">'+
        '<label>知识点</label><select id="f_topic"><option value="">全部</option>'+
          topics(S.sub).map(function(t){return '<option'+(S.topic===t?' selected':'')+'>'+esc(t)+'</option>';}).join('')+'</select>'+
        '<label>题型</label><select id="f_type"><option value="">全部</option>'+
          Object.keys(TYPES).map(function(k){return '<option value="'+k+'"'+(S.type===k?' selected':'')+'>'+TYPES[k]+'</option>';}).join('')+'</select>'+
        '<label>来源</label><select id="f_paper"><option value="">全部</option>'+
          ['一','二','三','四','五'].map(function(c){return '<option'+(S.paper===c?' selected':'')+'>模拟卷'+c+'</option>';}).join('')+'</select>'+
        '<label><input type="checkbox" id="f_shuffle"'+(S.shuffle?' checked':'')+'> 乱序</label></div>';
    }
    var n=S.list.length;
    if(!n){
      app.innerHTML=head+'<div class="card"><p class="q">当前筛选下没有题目。'+(S.mode==='wrong'?'错题本为空，先去练习吧。':'')+'</p></div>';
      return;
    }
    if(S.idx>=n) S.idx=n-1;
    var q=S.list[S.idx], id=qid(q), objective=(q.type==='single'||q.type==='tf');
    var body='<div class="meta"><span>'+esc(q.sub)+' · 模拟卷'+q.paper+' · '+esc(q.secName)+' · 第'+q.n+'题</span>'+
      '<span class="chip">'+esc(TYPES[q.type]||q.type)+'</span><span class="chip">'+esc(q.topic)+'</span>'+
      (st.wrong[id]?'<span class="chip" style="color:var(--bad);border-color:var(--bad)">错题</span>':'')+
      '<span style="margin-left:auto">'+(S.idx+1)+' / '+n+'</span></div>';
    body+='<div class="card"><p class="q">'+esc(q.q)+'</p>';
    if(objective){
      body+='<div class="opts">'+q.o.map(function(o,i){
        var cls='opt';
        if(S.chosen!==null){
          if(i===q.a) cls+=' right';
          else if(i===S.chosen) cls+=' wrong';
        }
        return '<button class="'+cls+'" data-opt="'+i+'"><span class="k">'+(q.type==='tf'?(i===0?'√':'×'):'ABCD'[i])+'</span><span>'+esc(o)+'</span></button>';
      }).join('')+'</div>';
    } else {
      body+='<button class="btn" id="reveal">'+(S.revealed?'已显示参考答案':'显示参考答案（先自己作答）')+'</button>';
      if(S.revealed){
        body+='<div class="fb"><b>参考答案</b><div class="ans">'+esc(q.a)+'</div></div>'+
          '<div class="acts"><button class="btn" data-self="1">自评：掌握了</button><button class="btn ghost" data-self="0">自评：还不会</button></div>';
      }
    }
    if(S.chosen!==null && objective){
      var ok=S.chosen===q.a;
      body+='<div class="fb"><b class="'+(ok?'ok':'bad')+'">'+(ok?'回答正确':'回答错误 · 正确答案：'+
        (q.type==='tf'?(q.a===0?'√ 正确':'× 错误'):'ABCD'[q.a]+'．'+q.o[q.a]))+'</b>'+
        (q.e?'<div class="ans">解析：'+esc(q.e)+'</div>':'')+
        '<div class="acts"><button class="btn ghost" data-self="'+(ok?1:0)+'">'+(ok?'移出错题本':'加入错题本')+'</button></div></div>';
    }
    body+='</div><div class="nav">'+
      '<button class="btn ghost" id="prev"'+(S.idx===0?' disabled':'')+'>← 上一题</button>'+
      '<span>'+(S.mode==='wrong'?'错题本':'共 '+n+' 题')+'</span>'+
      '<button class="btn" id="next"'+(S.idx===n-1?' disabled':'')+'>下一题 →</button></div>'+
      '<p class="hint">快捷键：← / → 切题，1–4 选选项，Enter 显示答案。</p>';
    app.innerHTML=head+body;
  }
  document.addEventListener('click',function(e){
    var t=e.target;
    var el=t.closest('[data-sub]');
    if(el){ S.sub=el.dataset.sub; S.topic=''; S.type=''; S.paper=''; S.mode='chapter'; rebuild(); render(); return; }
    el=t.closest('[data-mode]');
    if(el){ S.mode=el.dataset.mode; rebuild(); render(); return; }
    el=t.closest('[data-paper]');
    if(el){ S.paperNo=el.dataset.paper; rebuild(); render(); return; }
    el=t.closest('[data-opt]');
    if(el && S.list[S.idx]){
      var q=S.list[S.idx], i=+el.dataset.opt;
      if(S.chosen===null){ S.chosen=i; st.done[qid(q)]=1; markWrong(q,i!==q.a); save(); render(); }
      return;
    }
    el=t.closest('[data-self]');
    if(el && S.list[S.idx]){ markWrong(S.list[S.idx], el.dataset.self!=='1'); render(); return; }
    if(t.id==='reveal'){ S.revealed=true; st.done[qid(S.list[S.idx])]=1; save(); render(); return; }
    if(t.id==='prev' && S.idx>0){ S.idx--; S.chosen=null; S.revealed=false; render(); return; }
    if(t.id==='next' && S.idx<S.list.length-1){ S.idx++; S.chosen=null; S.revealed=false; render(); return; }
    if(t.id==='reset'){ if(confirm('清空本机全部做题与错题记录？')){ st={done:{},wrong:{},ok:{}}; save(); rebuild(); render(); } }
  });
  document.addEventListener('change',function(e){
    var t=e.target;
    if(t.id==='f_topic'){ S.topic=t.value; rebuild(); render(); }
    else if(t.id==='f_type'){ S.type=t.value; rebuild(); render(); }
    else if(t.id==='f_paper'){ S.paper=t.value; rebuild(); render(); }
    else if(t.id==='f_shuffle'){ S.shuffle=t.checked; rebuild(); render(); }
  });
  document.addEventListener('keydown',function(e){
    if(/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) return;
    var q=S.list[S.idx]; if(!q) return;
    if(e.key==='ArrowLeft' && S.idx>0){ S.idx--; S.chosen=null; S.revealed=false; render(); }
    else if(e.key==='ArrowRight' && S.idx<S.list.length-1){ S.idx++; S.chosen=null; S.revealed=false; render(); }
    else if(e.key==='Enter' && !S.revealed && q.type!=='single' && q.type!=='tf'){ S.revealed=true; render(); }
    else if(/^[1-4]$/.test(e.key) && (q.type==='single'||q.type==='tf') && S.chosen===null){
      var i=+e.key-1; if(i<q.o.length){ S.chosen=i; st.done[qid(q)]=1; markWrong(q,i!==q.a); save(); render(); }
    }
  });
  rebuild(); render();
})();
</script>
</body>
</html>
'''
out = HTML.replace('__BANK__', json.dumps(BANK, ensure_ascii=False, separators=(',', ':')))
p = ROOT / 'quiz/stem.html'
p.write_text(out, encoding='utf-8')
print(f'built {p.relative_to(ROOT)} ({p.stat().st_size} bytes, {len(BANK)} questions)')
