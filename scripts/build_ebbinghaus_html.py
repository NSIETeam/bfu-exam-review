#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Emit the offline single-file Ebbinghaus suite, printable schedule, README and ZIP."""
import json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'ebbinghaus'
CARDS = json.loads((OUT / 'data/cards.json').read_text(encoding='utf-8'))

HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>艾宾浩斯遗忘曲线复习套件 · 北京林业大学考试复习</title>
<meta name="description" content="覆盖习概、毛概、概率论、数据结构、计组、数电 637 张记忆卡；按艾宾浩斯遗忘曲线 5 分钟→30 分钟→12 小时→1/2/4/7/15/30 天间隔重复">
<style>
:root{--ink:#111;--paper:#fff;--hair:#d9d9d9;--mid:#6b6b6b;--soft:#f5f5f5;--bad:#b00020;--ok:#0b5d3b;
--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;line-height:1.65;font-size:15px}
.wrap{max-width:900px;margin:0 auto;padding:0 18px}
header.top{border-bottom:1px solid var(--ink);position:sticky;top:0;background:var(--paper);z-index:5}
.topin{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:10px 0}
.home-link{font-family:var(--mono);font-size:11px;text-decoration:none;color:var(--mid);border:1px solid var(--hair);padding:4px 8px;white-space:nowrap}
.home-link:hover{color:var(--ink);border-color:var(--ink)}
.brand{font-weight:700;font-size:17px;letter-spacing:.03em;margin-right:auto;color:var(--ink);text-decoration:none}
.brand span{font-weight:400;color:var(--mid);font-size:13px;margin-left:6px}
.hero{padding:26px 0 18px;border-bottom:1px solid var(--hair)}
.hero h1{margin:0 0 6px;font-size:24px;letter-spacing:.02em}
.hero p{margin:0;color:var(--mid);font-size:13.5px}
.curve{display:flex;gap:0;flex-wrap:wrap;margin:18px 0 0;border:1px solid var(--hair)}
.curve .node{flex:1;min-width:78px;padding:8px 6px;text-align:center;border-right:1px solid var(--hair);font-family:var(--mono);font-size:11px}
.curve .node:last-child{border-right:0}
.curve .node b{display:block;font-size:12px;color:var(--ink);margin-top:2px}
.curve .node small{color:var(--mid)}
.tabs{display:flex;gap:0;border-bottom:1px solid var(--hair);overflow-x:auto}
.tab{border:0;background:none;padding:11px 15px;font-size:14px;cursor:pointer;color:var(--mid);border-bottom:2px solid transparent;white-space:nowrap;font-family:inherit}
.tab.on{color:var(--ink);border-bottom-color:var(--ink);font-weight:700}
main{padding:20px 0 80px}
.dash{display:grid;grid-template-columns:repeat(auto-fill,minmax(135px,1fr));gap:9px;margin-bottom:18px}
.stat{border:1px solid var(--hair);padding:12px 13px}
.stat .n{font-family:var(--mono);font-size:23px;font-weight:700;line-height:1.25}
.stat .l{font-size:12px;color:var(--mid)}
.bar{height:4px;background:var(--hair);margin:10px 0 18px}
.bar i{display:block;height:100%;background:var(--ink);width:0}
.filters{display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding:11px 12px;border:1px solid var(--hair);margin-bottom:14px}
.filters label{font-size:12px;color:var(--mid)}
select,input[type=text],input[type=file]{font-family:inherit;font-size:13px;padding:5px 7px;border:1px solid var(--hair);background:var(--paper);color:var(--ink)}
.btn{border:1px solid var(--ink);background:var(--paper);color:var(--ink);padding:7px 13px;cursor:pointer;font-size:13px;font-family:inherit;border-radius:2px}
.btn:hover{background:var(--soft)}
.btn.pri{background:var(--ink);color:var(--paper)}
.btn.ghost{border-color:var(--hair);color:var(--mid)}
.btn:disabled{opacity:.35;cursor:default}
.card{border:1px solid var(--ink);padding:22px 24px;min-height:230px;display:flex;flex-direction:column}
.meta{font-family:var(--mono);font-size:11px;color:var(--mid);display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:14px}
.chip{border:1px solid var(--hair);padding:1px 7px;color:var(--mid);font-size:11px}
.q{font-size:17px;line-height:1.7;margin:0 0 16px;white-space:pre-wrap}
.back{margin-top:auto;padding-top:14px;border-top:1px dashed var(--hair)}
.back .ans{white-space:pre-wrap;font-size:14.5px;line-height:1.8}
.grades{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}
.grades .btn{flex:1;min-width:120px;padding:10px}
.grades .btn small{display:block;font-size:11px;opacity:.75;font-family:var(--mono);margin-top:2px}
.grades .g1{border-color:var(--bad);color:var(--bad)}
.grades .g2{border-color:var(--mid)}
.grades .g3{border-color:var(--ok);color:var(--ok)}
.hint{font-size:12px;color:var(--mid);margin:10px 0}
.section{border:1px solid var(--hair);padding:16px 18px;margin-bottom:14px}
.section h2{margin:0 0 10px;font-size:16px}
.section li,.section p{font-size:14px}
table{width:100%;border-collapse:collapse;font-size:13px;margin:10px 0}
th,td{border:1px solid var(--hair);padding:6px 8px;text-align:center}
th{background:var(--soft);font-weight:600}
td.l,th.l{text-align:left}
.print-only{display:none}
footer.foot{border-top:1px solid var(--hair);padding:18px 0;font-size:12px;color:var(--mid);display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px}
@media(max-width:560px){
  .topin{padding:8px 18px 0}
  .home-link{display:inline-block;min-height:32px;padding:6px 8px}
  .brand{display:block;width:100%;margin:2px 0 0}
  .card{padding:16px}.q{font-size:15px}
  .btn,.tab{min-height:34px}
  .tab{padding:11px 13px}
  select,input[type=text],input[type=file]{min-height:34px}
  .grades .btn{min-width:0;min-height:40px;padding:10px 6px}
  .curve .node{min-width:62px;padding:7px 4px}
  .section{overflow-x:auto}
}
@media print{
  header.top,.tabs,.filters,.btn,.hint,footer.foot,.hero .curve{display:none!important}
  .print-only{display:block}.wrap{max-width:none;padding:0}
  .section{border:0;padding:0}table{font-size:11px}th,td{padding:4px}
}
</style>
</head>
<body>
<header class="top"><div class="wrap topin">
<a class="home-link" href="../index.html">资料下载</a>
<a class="home-link" href="../quiz/xi.html">习概刷题</a>
<a class="home-link" href="../quiz/mao.html">毛概刷题</a>
<a class="home-link" href="../quiz/stem.html">理工科题库</a>
<a class="brand" href="#/">艾宾浩斯<span>复习套件</span></a>
</div></header>
<div class="wrap hero">
  <h1>艾宾浩斯遗忘曲线复习套件</h1>
  <p>北京林业大学期末考试 / 转专业考试 / 补考重修 · 六科 <b>__N__</b> 张记忆卡 · 离线可用 · 进度只存本机</p>
  <div class="curve" id="curve"></div>
</div>
<div class="tabs" id="tabs"></div>
<main class="wrap" id="app"></main>
<footer class="wrap foot">
  <span>口诀与主线来自本站习概/毛概题库；公式与真题卡来自六科讲义与模拟卷</span>
  <span>无服务器 · 无账号 · 支持导出/导入备份</span>
</footer>
<script>window.CARDS=__CARDS__;</script>
<script>
(function(){
  var CARDS=window.CARDS, KEY='bfu_ebbinghaus_v1';
  var STAGES=[
    {t:5*60*1000,l:'5 分钟后',s:'5分'},
    {t:30*60*1000,l:'30 分钟后',s:'30分'},
    {t:12*3600*1000,l:'12 小时后',s:'12时'},
    {t:24*3600*1000,l:'1 天后',s:'1天'},
    {t:2*24*3600*1000,l:'2 天后',s:'2天'},
    {t:4*24*3600*1000,l:'4 天后',s:'4天'},
    {t:7*24*3600*1000,l:'7 天后',s:'7天'},
    {t:15*24*3600*1000,l:'15 天后',s:'15天'},
    {t:30*24*3600*1000,l:'30 天后',s:'30天'}
  ];
  var SUBS=['习概','毛概','概率论','数据结构','计算机组成原理','数字电子技术'];
  var KINDS=['口诀速记','章节主线','必背要点','公式速记','真题记忆'];
  var st={};
  try{st=JSON.parse(localStorage.getItem(KEY)||'{}');}catch(e){st={};}
  if(!st.c) st.c={}; if(!st.log) st.log=[];
  if(!st.cfg) st.cfg={dailyNew:30,sub:'',kind:''};
  function save(){try{localStorage.setItem(KEY,JSON.stringify(st));}catch(e){}}
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){
    return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function dayKey(ts){var d=new Date(ts);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');}
  var UI={tab:'review',show:false,queue:[],pos:0,browseIdx:0,kw:''};
  function cardState(id){var x=st.c[id];return x||{s:0,due:0,reps:0,lapses:0};}
  function isMastered(x){return x.s>=9;}
  function eligible(c){
    if(st.cfg.sub && c.sub!==st.cfg.sub) return false;
    if(st.cfg.kind && c.kind!==st.cfg.kind) return false;
    return true;
  }
  function buildQueue(){
    var now=Date.now(), due=[], fresh=[];
    CARDS.forEach(function(c){
      if(!eligible(c)) return;
      var x=cardState(c.id);
      if(isMastered(x)) return;
      if(x.reps>0 && x.due<=now) due.push(c);
      else if(x.reps===0) fresh.push(c);
    });
    due.sort(function(a,b){return cardState(a.id).due-cardState(b.id).due;});
    var cap=st.cfg.dailyNew==='all'?fresh.length:+st.cfg.dailyNew;
    UI.queue=due.concat(fresh.slice(0,cap));
    UI.pos=0; UI.show=false;
  }
  function reviewCountToday(){var d=dayKey(Date.now());return st.log.filter(function(x){return dayKey(x.t)===d;}).length;}
  function streak(){
    var days={}; st.log.forEach(function(x){days[dayKey(x.t)]=1;});
    var n=0, d=new Date();
    if(!days[dayKey(d)]) d.setDate(d.getDate()-1);
    while(days[dayKey(d)]){n++;d.setDate(d.getDate()-1);}
    return n;
  }
  function masteredCount(){return CARDS.filter(function(c){return isMastered(cardState(c.id));}).length;}
  function grade(g){
    var c=UI.queue[UI.pos]; if(!c) return;
    var now=Date.now(), x=cardState(c.id), s=x.s||0;
    if(g===1){ s=0; x.lapses=(x.lapses||0)+1; }
    else if(g===2){ s=Math.max(0,s-1); x.lapses=(x.lapses||0)+1; }
    else { s=Math.min(9,s+1); }
    var due;
    if(s>=9){ due=now+90*24*3600*1000; }
    else if(g===1){ due=now+STAGES[0].t; }
    else if(g===2){ due=now+Math.max(10*60*1000, Math.min(STAGES[Math.max(0,s-1)].t, 30*60*1000)); }
    else { due=now+STAGES[s-1].t; }
    st.c[c.id]={s:s,due:due,last:now,reps:(x.reps||0)+1,lapses:x.lapses||0};
    st.log.push({t:now,g:g,id:c.id,sub:c.sub});
    if(st.log.length>5000) st.log=st.log.slice(-5000);
    save();
    if(UI.pos<UI.queue.length-1){UI.pos++;UI.show=false;}
    else {UI.pos=UI.queue.length;UI.show=false;}
    render();
  }
  function renderTabs(){
    document.getElementById('curve').innerHTML=STAGES.map(function(s,i){
      return '<div class="node"><small>第'+(i+1)+'次</small><b>'+s.s+'</b></div>';
    }).join('')+'<div class="node"><small>完成</small><b>长期掌握</b></div>';
    document.getElementById('tabs').innerHTML=[
      ['review','今日复习'],['browse','自由浏览'],['plan','30 天打卡表'],['guide','方法与数据']
    ].map(function(t){return '<button class="tab'+(UI.tab===t[0]?' on':'')+'" data-tab="'+t[0]+'">'+t[1]+'</button>';}).join('');
  }
  function dash(){
    var now=Date.now();
    var due=0,fresh=0;
    CARDS.forEach(function(c){
      if(!eligible(c))return;
      var x=cardState(c.id);
      if(!isMastered(x)&&x.reps>0&&x.due<=now)due++;
      else if(x.reps===0)fresh++;
    });
    var m=masteredCount();
    var items=[[due,'已到期复习'],[fresh,'待学新卡'],[reviewCountToday(),'今日已复习'],[streak(),'连续打卡(天)'],[m,'长期掌握'],[CARDS.length,'卡片总数']];
    var pct=(m/CARDS.length*100).toFixed(1);
    return '<div class="dash">'+items.map(function(i){return '<div class="stat"><div class="n">'+i[0]+'</div><div class="l">'+i[1]+'</div></div>';}).join('')+'</div>'+
      '<div class="bar"><i style="width:'+pct+'%"></i></div>';
  }
  function filterBar(){
    return '<div class="filters">'+
      '<label>科目</label><select id="f_sub"><option value="">全部</option>'+
      SUBS.map(function(s){return '<option'+(st.cfg.sub===s?' selected':'')+'>'+s+'</option>';}).join('')+'</select>'+
      '<label>类型</label><select id="f_kind"><option value="">全部</option>'+
      KINDS.map(function(k){return '<option'+(st.cfg.kind===k?' selected':'')+'>'+k+'</option>';}).join('')+'</select>'+
      '<label>每日新卡</label><select id="f_new">'+
      [10,20,30,50,'all'].map(function(v){return '<option value="'+v+'"'+(String(st.cfg.dailyNew)===String(v)?' selected':'')+'>'+(v==='all'?'不限':v+' 张')+'</option>';}).join('')+'</select>'+
      '<button class="btn ghost" id="reset">重置进度</button></div>';
  }
  function reviewHTML(){
    var h=dash()+filterBar();
    if(UI.pos>=UI.queue.length){
      h+='<div class="card"><p class="q">今日队列已完成。</p><p class="hint">'+
        (UI.queue.length?'按遗忘曲线，下一批到期卡将按 5 分钟 / 30 分钟 / 12 小时 / 1 天… 自动出现；刷新页面即可继续。':'当前筛选下没有到期卡或新卡；可切换科目/类型，或去「自由浏览」提前预热。')+
        '</p><div class="acts"><button class="btn pri" id="again">重新生成队列</button></div></div>';
      return h;
    }
    var c=UI.queue[UI.pos], x=cardState(c.id);
    var stage=x.s?('第 '+x.s+' / 9 次 · 下次 '+STAGES[Math.min(8,x.s)].l):'新卡';
    h+='<div class="meta"><span>'+(UI.pos+1)+' / '+UI.queue.length+'</span><span class="chip">'+esc(c.sub)+'</span>'+
      '<span class="chip">'+esc(c.kind)+'</span><span class="chip">'+esc(stage)+'</span>'+
      (x.reps?'<span class="chip">已复习 '+x.reps+' 次</span>':'')+'</div>';
    h+='<div class="card"><div class="meta"><span>'+esc(c.ch||'')+'</span>'+(c.src?'<span class="chip">'+esc(c.src)+'</span>':'')+'</div>'+
      '<p class="q">'+esc(c.q)+'</p>';
    if(UI.show){
      h+='<div class="back"><div class="meta"><span>参考答案 / 记忆要点</span></div><div class="ans">'+esc(c.a)+'</div></div>'+
        '<div class="grades">'+
        '<button class="btn g1" data-grade="1">忘了<small>1 · 5 分钟后重来</small></button>'+
        '<button class="btn g2" data-grade="2">模糊<small>2 · 约 10 分钟后重来</small></button>'+
        '<button class="btn g3" data-grade="3">记住<small>3 · 进入下一复习间隔</small></button></div>';
    } else {
      h+='<div style="margin-top:auto"><button class="btn pri" id="show">显示答案（先合上书写回忆）</button></div>';
    }
    h+='</div><p class="hint">快捷键：空格 翻卡 · 1 忘了 · 2 模糊 · 3 记住。评分决定下一次出现时间，答错会自动提前到 5 分钟后。</p>';
    return h;
  }
  function browseHTML(){
    var kw=UI.kw.toLowerCase();
    var arr=CARDS.filter(function(c){
      if(st.cfg.sub&&c.sub!==st.cfg.sub)return false;
      if(st.cfg.kind&&c.kind!==st.cfg.kind)return false;
      if(kw&&(c.q+c.a+c.ch).toLowerCase().indexOf(kw)<0)return false;
      return true;
    });
    if(UI.browseIdx>=arr.length)UI.browseIdx=0;
    var h=filterBar()+'<div class="filters"><label>关键词</label><input type="text" id="kw" value="'+esc(UI.kw)+'" placeholder="搜索口诀、公式、考点…">'+
      '<span style="font-size:12px;color:var(--mid);margin-left:auto">匹配 '+arr.length+' 张</span></div>';
    if(!arr.length)return h+'<div class="card"><p class="q">没有符合条件的卡片。</p></div>';
    var c=arr[UI.browseIdx], x=cardState(c.id);
    h+='<div class="meta"><span>'+(UI.browseIdx+1)+' / '+arr.length+'</span><span class="chip">'+esc(c.sub)+'</span>'+
      '<span class="chip">'+esc(c.kind)+'</span><span class="chip">'+esc(c.ch||'')+'</span>'+
      '<span class="chip">'+(x.s?('已复习 '+x.s+'/9 次'):'未学')+'</span></div>';
    h+='<div class="card"><p class="q">'+esc(c.q)+'</p><div class="back"><div class="ans">'+esc(c.a)+'</div></div></div>'+
      '<div class="nav" style="display:flex;gap:8px;justify-content:space-between;margin-top:12px">'+
      '<button class="btn ghost" id="b_prev"'+(UI.browseIdx===0?' disabled':'')+'>← 上一张</button>'+
      '<button class="btn" id="b_next"'+(UI.browseIdx===arr.length-1?' disabled':'')+'>下一张 →</button></div>';
    return h;
  }
  function planHTML(){
    var start=new Date(); start.setHours(0,0,0,0);
    var rows='';
    for(var d=1;d<=30;d++){
      var day=new Date(start.getTime()+(d-1)*86400000);
      var ds=(day.getMonth()+1)+'/'+day.getDate();
      var rev=STAGES.map(function(s,i){
        var k=i+1;
        var back=k-1;
        return (d>back && (d-back)<=30)?'D'+(d-back):'';
      }).filter(Boolean).join(' ');
      rows+='<tr><td>D'+d+'</td><td>'+ds+'</td><td>新学一组</td><td class="l">'+rev+'</td><td>□</td></tr>';
    }
    return '<div class="section"><h2>30 天艾宾浩斯打卡表（打印版）</h2>'+
      '<p>每行 D 表示当天新学的一组卡片；「复习节点」列中的 D1、D2、D4… 表示要复习哪一天学过的内容。示例：D10 当天要复习 D9（1 天后）、D8（2 天后）、D6（4 天后）、D3（7 天后）的新卡；新卡数可自定（建议每天 20～30 张）。</p>'+
      '<table><thead><tr><th>天次</th><th>日期</th><th>新学</th><th class="l">当日复习节点</th><th>完成</th></tr></thead><tbody>'+rows+'</tbody></table>'+
      '<p class="hint">打印：Ctrl+P /  Cmd+P（本页已针对打印隐藏导航与按钮）。</p></div>';
  }
  function guideHTML(){
    return '<div class="section"><h2>一、为什么是这 9 个间隔</h2>'+
      '<p>艾宾浩斯遗忘曲线表明：新学内容在最初 24 小时内遗忘最快，之后放缓。本套件把复习安排在 <b>5 分钟 → 30 分钟 → 12 小时 → 1 天 → 2 天 → 4 天 → 7 天 → 15 天 → 30 天</b>，每次在「快要忘掉」时重新提取，把短期记忆转为长期记忆。完成第 9 次后标记为「长期掌握」，不再进入日常队列。</p>'+
      '<p>三档评分：答不出点「忘了」，5 分钟后重来；记不全点「模糊」，约 10 分钟后重来；能完整复述点「记住」，进入下一间隔。系统按每张卡独立计时，不会把整组卡片一刀切。</p></div>'+
      '<div class="section"><h2>二、怎么配合本资料站使用</h2><ol>'+
      '<li><b>先刷题，再建记忆卡</b>：习概 / 毛概 / 理工科题库做完一轮，把错题与易混点对应的记忆卡优先复习。</li>'+
      '<li><b>政治理论（习概、毛概）</b>：用「口诀速记」和「章节主线」卡过一遍，再回刷题站做章节题；口诀卡已内置易混点提醒。</li>'+
      '<li><b>理工科</b>：用「公式速记 / 必背要点」背公式与概念，用「真题记忆」卡反复过选择、判断、填空；计算大题仍要在纸上手算。</li>'+
      '<li><b>考前 7 天</b>：以「自由浏览」按科目快速扫全部卡片，配合 5 套模拟卷限时闭卷。</li></ol></div>'+
      '<div class="section"><h2>三、适用范围与边界</h2>'+
      '<p>适用北京林业大学课程期末考试、转专业考试、补考与重修自测，以及日常查漏补缺。卡片内容由本资料站已核验的题库口诀、讲义速记与模拟卷答案整理，<b>不替代教材、课堂讲授与教师发布的复习范围</b>；真题结构以校内最新安排为准。</p></div>'+
      '<div class="section"><h2>四、数据管理（隐私）</h2>'+
      '<p>所有复习进度保存在当前浏览器 localStorage，无服务器、无账号、不上传。换设备或清理浏览器数据会丢失，建议定期导出备份。</p>'+
      '<div style="display:flex;gap:8px;flex-wrap:wrap">'+
      '<button class="btn" id="export">导出进度 JSON</button>'+
      '<button class="btn" id="impbtn">导入进度 JSON</button><input type="file" id="import" accept="application/json,.json" style="display:none">'+
      '<button class="btn ghost" id="reset2">清空全部进度</button></div></div>';
  }
  function render(){
    renderTabs();
    var app=document.getElementById('app');
    app.innerHTML=UI.tab==='review'?reviewHTML():UI.tab==='browse'?browseHTML():UI.tab==='plan'?planHTML():guideHTML();
  }
  document.addEventListener('click',function(e){
    var t=e.target, el=t.closest('[data-tab]');
    if(el){UI.tab=el.dataset.tab;if(UI.tab==='review')buildQueue();render();return;}
    el=t.closest('[data-grade]'); if(el){grade(+el.dataset.grade);return;}
    if(t.id==='show'){UI.show=true;render();return;}
    if(t.id==='again'){buildQueue();render();return;}
    if(t.id==='b_prev'&&UI.browseIdx>0){UI.browseIdx--;render();return;}
    if(t.id==='b_next'){UI.browseIdx++;render();return;}
    if(t.id==='reset'||t.id==='reset2'){if(confirm('清空本机全部复习进度与打卡记录？')){st.c={};st.log=[];save();buildQueue();render();}return;}
    if(t.id==='export'){
      var blob=new Blob([JSON.stringify(st)],{type:'application/json'}), a=document.createElement('a');
      a.href=URL.createObjectURL(blob);a.download='bfu-ebbinghaus-progress.json';a.click();
      setTimeout(function(){URL.revokeObjectURL(a.href);},1000);return;
    }
    if(t.id==='impbtn'){document.getElementById('import').click();return;}
  });
  document.addEventListener('change',function(e){
    var t=e.target;
    if(t.id==='f_sub'){st.cfg.sub=t.value;save();buildQueue();UI.browseIdx=0;render();}
    else if(t.id==='f_kind'){st.cfg.kind=t.value;save();buildQueue();UI.browseIdx=0;render();}
    else if(t.id==='f_new'){st.cfg.dailyNew=t.value;save();buildQueue();render();}
    else if(t.id==='import'&&t.files[0]){
      var r=new FileReader();
      r.onload=function(){try{var d=JSON.parse(r.result);if(!d.c||!d.log)throw 0;st=d;save();buildQueue();render();alert('导入成功');}catch(err){alert('文件格式不对');}};
      r.readAsText(t.files[0]);
    }
  });
  document.addEventListener('input',function(e){if(e.target.id==='kw'){UI.kw=e.target.value;UI.browseIdx=0;render();var x=document.getElementById('kw');if(x){x.focus();x.setSelectionRange(x.value.length,x.value.length);}}});
  document.addEventListener('keydown',function(e){
    if(/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName))return;
    if(UI.tab==='review'&&UI.pos<UI.queue.length){
      if(e.key===' '){e.preventDefault();if(!UI.show){UI.show=true;render();}}
      else if(UI.show&&/^[123]$/.test(e.key)){e.preventDefault();grade(+e.key);}
    }
  });
  buildQueue(); render();
})();
</script>
</body>
</html>
'''
out = HTML.replace('__N__', str(len(CARDS))).replace('__CARDS__', json.dumps(CARDS, ensure_ascii=False, separators=(',', ':')))
(OUT / 'index.html').write_text(out, encoding='utf-8')
print('built ebbinghaus/index.html', len(out), 'bytes')

# standalone printable schedule (generated directly, static rows)
import datetime
start_day = datetime.date.today()
rows = []
for d in range(1, 31):
    day = start_day + datetime.timedelta(days=d-1)
    rev = ' '.join('D%d' % (d - (i)) for i in (1, 2, 4, 7, 15, 30) if d > i and (d - i) <= 30)
    rows.append('<tr><td>D%d</td><td>%d/%d</td><td>新学一组</td><td class="l">%s</td><td>□</td></tr>' %
                (d, day.month, day.day, rev))
printable = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>艾宾浩斯 30 天打卡表 · 北林考试复习</title>
<style>body{font-family:"PingFang SC","Microsoft YaHei",sans-serif;max-width:860px;margin:24px auto;padding:0 16px;color:#111}
h1{font-size:20px}table{width:100%;border-collapse:collapse;font-size:12px}th,td{border:1px solid #ccc;padding:4px 6px;text-align:center}th{background:#f5f5f5}
td.l,th.l{text-align:left}p{font-size:13px;color:#444}</style></head><body>
<h1>艾宾浩斯 30 天打卡表（北京林业大学期末考试 / 转专业考试复习）</h1>
<p>每行 D 表示当天新学的一组卡片；「当日复习节点」列中的 D1、D2、D4… 表示要复习哪一天学过的内容。示例：D10 当天要复习 D9（1 天后）、D8（2 天后）、D6（4 天后）、D3（7 天后）的新卡；新卡数可自定（建议每天 20～30 张）。</p>
<table><thead><tr><th>天次</th><th>日期</th><th>新学</th><th class="l">当日复习节点</th><th>完成</th></tr></thead><tbody>''' + ''.join(rows) + '''</tbody></table>
<p>打印：Ctrl+P / Cmd+P · 适用期末考试、转专业考试、补考重修与课程自测；以本校最新考纲与教师要求为准。</p>
</body></html>'''
(OUT / '30天打卡表.html').write_text(printable, encoding='utf-8')
print('built ebbinghaus/30天打卡表.html')

readme = '''# 艾宾浩斯遗忘曲线复习套件

面向**北京林业大学**期末考试、转专业考试、补考重修与课程自测的离线间隔重复复习工具。

- 打开 `index.html` 即可使用（单文件，无需联网、无需后端；进度保存在浏览器 `localStorage`）。
- 记忆卡共 **%d 张**：习概 107（口诀速记 + 章节主线）、毛概 53、概率论 69、数据结构 144、计算机组成原理 139、数字电子技术 125。
- 卡片来源：本站习概/毛概题库的口诀与主线、六科快速复习公式/要点、五套模拟卷客观题与标准答案。
- 复习间隔：5 分钟 → 30 分钟 → 12 小时 → 1 天 → 2 天 → 4 天 → 7 天 → 15 天 → 30 天（共 9 次，第 9 次后长期掌握）。
- 三档自评：忘了（5 分钟后重来）/ 模糊（约 10 分钟后）/ 记住（进入下一间隔）。
- 功能：今日复习队列、自由浏览与关键词搜索、30 天打印打卡表、进度 JSON 导出/导入。
- `30天打卡表.html`：可单独打印的纸质打卡表。
- `data/cards.json`：结构化卡片数据，便于二次加工。

重建命令（在仓库根执行）：

```bash
python scripts/build_ebbinghaus.py
python scripts/build_ebbinghaus_html.py
```
''' % len(CARDS)
(OUT / 'README.md').write_text(readme, encoding='utf-8')

zp = OUT / '艾宾浩斯复习套件.zip'
with zipfile.ZipFile(zp, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for rel in ['index.html', '30天打卡表.html', 'README.md', 'data/cards.json']:
        z.write(OUT / rel, arcname='艾宾浩斯复习套件/' + rel)
with zipfile.ZipFile(zp) as z:
    assert z.testzip() is None
print('built zip', zp.stat().st_size)
