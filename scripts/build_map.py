# -*- coding: utf-8 -*-
"""生成全站个人知识欠缺图谱 map.html（单文件离线可用）"""
import json, re, collections
from pathlib import Path

ROOT = Path(r"C:\Users\admin\WorkBuddy\King's Workplace\期末复习\final-review-hub")
D = json.load(open(r"C:\Users\admin\AppData\Local\Temp\map_data.json", encoding="utf-8"))

CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8,
      "九": 9, "十": 10, "十一": 11, "十二": 12, "十三": 13, "十四": 14,
      "十五": 15, "十六": 16, "十七": 17, "十八": 18}


def ch_no(s):
    m = re.search(r"第([一二三四五六七八九十]+)章", s or "")
    if m:
        return CN.get(m.group(1))
    m = re.search(r"^第\s*(\d+)\s*章", s or "")
    if m:
        return int(m.group(1))
    if (s or "").startswith("导论"):
        return 0
    return None


def clean_topic(t):
    if not t or "（每题" in t or "（共" in t:
        return "综合与其他"
    return t


def build_politics(key, label):
    src = D[key]
    site, chs, qbs, rush = src["site"], src["ch"], src["qb"], src["rush"]
    chmap = {c["n"]: c for c in chs}
    groups = []
    for c in chs:
        kps = [{"id": p[0], "name": p[1]} for p in (c.get("kps") or [])]
        groups.append({
            "id": str(c["n"]),
            "name": (("导论 · " if c["n"] == 0 else "第%d章 · " % c["n"]) + c["t"]),
            "short": c["t"],
            "w": site["weights"].get(c["n"], 2),
            "kps": kps,
            "qs": [[q["i"], q.get("k", ""), q["t"]] for q in qbs if q["c"] == c["n"]],
            "cards": [], "rush": []
        })
    gidx = {g["id"]: g for g in groups}
    seq = 0
    for pt in rush["points"]:
        if key == "xi":
            if pt["ch"].startswith("导论"):
                g = gidx.get("intro")
                if not g:
                    g = {"id": "intro", "name": "导论 · 2026 秋官方要点", "short": "导论",
                         "w": 3, "kps": [], "qs": [], "cards": [], "rush": []}
                    groups.insert(0, g); gidx["intro"] = g
            else:
                n = ch_no(pt["ch"])
                g = gidx.get(str(n)) if n is not None else None
        else:
            g = gidx.get("high")
            if not g:
                g = {"id": "high", "name": "冲刺高频考点与五天节奏", "short": "冲刺高频 20 条",
                     "w": 5, "kps": [], "qs": [], "cards": [], "rush": []}
                groups.append(g)
                gidx["high"] = g
        if g:
            for it in pt["items"]:
                seq += 1
                g["rush"].append([it["lv"], it["t"], "P%04d" % seq])
    return {"name": label, "key": site["key"], "qkey": site["key"] + ".v2",
            "quiz": "quiz/%s.html" % ("xi" if key == "xi" else "mao"),
            "rushUrl": "quiz/%s.html#/rush" % ("xi" if key == "xi" else "mao"),
            "wrongUrl": "quiz/%s.html#/wrong" % ("xi" if key == "xi" else "mao"),
            "groups": groups, "pol": True}


def build_stem(sub, label, key):
    qs = [q for q in D["stem"] if q["sub"] == sub]
    groups = []
    gidx = {}
    for q in qs:
        t = clean_topic(q.get("topic"))
        if t not in gidx:
            g = {"id": t, "name": t, "short": t, "w": 3, "kps": [], "qs": [], "cards": [], "rush": []}
            groups.append(g)
            gidx[t] = g
        qid = "|".join([q["sub"], q["paper"], q["sec"], str(q["n"])])
        gidx[t]["qs"].append([qid, "", q["type"]])
    return {"name": label, "key": key, "qkey": "stem", "quiz": "quiz/stem.html",
            "rushUrl": "", "wrongUrl": "", "groups": groups, "pol": False}


subs = [build_politics("xi", "习概"), build_politics("mao", "毛概"),
        build_stem("概率论", "概率论", "prob"),
        build_stem("数据结构", "数据结构", "ds"),
        build_stem("计算机组成原理", "计算机组成原理", "co"),
        build_stem("数字电子技术", "数字电子技术", "de")]

# 记忆卡按科目归组
cards_out = []
by_sub = collections.defaultdict(list)
for c in D["cards"]:
    by_sub[c["sub"]].append(c)

SUBMAP = {"习概": 0, "毛概": 1, "概率论": 2, "数据结构": 3, "计算机组成原理": 4, "数字电子技术": 5}
for sub, lst in by_sub.items():
    si = SUBMAP[sub]
    s = subs[si]
    by_id = {g["id"]: g for g in s["groups"]}
    for c in lst:
        if s["pol"]:
            n = ch_no(c["ch"])
            gid = str(n) if n is not None else None
        else:
            gid = clean_topic(c["ch"])
            if gid not in by_id:
                for g in s["groups"]:
                    if g["id"] in (c["ch"] or ""):
                        gid = g["id"]; break
            if gid not in by_id:
                gid = "速记补充"
                if gid not in by_id:
                    g = {"id": gid, "name": "速记补充卡片", "short": "速记补充", "w": 2,
                         "kps": [], "qs": [], "cards": [], "rush": []}
                    s["groups"].append(g); by_id[gid] = g
        if gid in by_id:
            by_id[gid]["cards"].append(c["id"])
            cards_out.append([c["id"], si, gid, c["kind"], c["ch"]])

DATA = {"subs": subs, "cards": cards_out}
payload = json.dumps(DATA, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>个人知识欠缺图谱 | bfu-exam-review</title>
<style>
:root{--ink:#111;--paper:#fff;--mid:#666;--hair:#ddd;--soft:#f6f6f6;--mono:ui-monospace,SFMono-Regular,Consolas,monospace;--serif:"Songti SC","SimSun",Georgia,serif}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
.wrap{max-width:1320px;margin:0 auto;padding:28px 30px 60px}
header{border-bottom:2px solid var(--ink);padding-bottom:16px;margin-bottom:18px}
.kicker{font:11px/1.4 var(--mono);letter-spacing:.12em;color:var(--mid);text-transform:uppercase}
h1{font:600 30px/1.3 var(--serif);margin:6px 0 6px}
h2{font:600 18px/1.4 var(--serif);margin:22px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--ink)}
h3{font:600 15px/1.4 var(--serif);margin:0 0 6px}
p{margin:6px 0}
.lede{color:var(--mid);font-size:13px;max-width:900px}
a{color:inherit;text-decoration:none}
a:hover{text-decoration:underline}
.btn{display:inline-block;border:1px solid var(--ink);background:var(--paper);color:var(--ink);padding:6px 12px;font:12px var(--mono);cursor:pointer;white-space:nowrap}
.btn:hover{background:var(--ink);color:var(--paper);text-decoration:none}
.btn.solid{background:var(--ink);color:var(--paper)}
.btn.solid:hover{background:#333}
.btn.sm{padding:3px 8px;font-size:11px}
.nav{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:18px;font:12px var(--mono)}
.nav a{border:1px solid var(--hair);padding:4px 9px}
.nav a:hover{border-color:var(--ink);text-decoration:none}
.stats{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:0 0 14px}
.stat{border:1px solid var(--ink);padding:10px 12px}
.stat b{display:block;font:600 26px/1.2 var(--mono)}
.stat span{font-size:11px;color:var(--mid)}
.bar{height:6px;background:var(--soft);border:1px solid var(--hair);position:relative;overflow:hidden}
.bar i{display:block;height:100%;background:var(--ink)}
.bar i.weak{background:repeating-linear-gradient(45deg,var(--ink) 0 3px,transparent 3px 6px)}
.toolbar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;border:1px solid var(--ink);padding:10px 12px;margin-bottom:16px}
.tabs{display:flex;gap:0;flex-wrap:wrap}
.tabs button{border:1px solid var(--ink);background:var(--paper);color:var(--ink);padding:5px 11px;font:12px var(--serif);cursor:pointer;margin-right:-1px}
.tabs button.on{background:var(--ink);color:var(--paper)}
.sep{width:1px;height:20px;background:var(--hair);margin:0 4px}
select{border:1px solid var(--ink);background:var(--paper);padding:5px 8px;font:12px var(--mono);color:var(--ink)}
.sp{flex:1}
.legend{display:flex;gap:14px;flex-wrap:wrap;font:11px var(--mono);color:var(--mid);margin:0 0 12px}
.legend span{display:flex;align-items:center;gap:5px}
.sw{width:12px;height:12px;display:inline-block;border:1px solid var(--ink)}
.sw.master{background:var(--ink)}
.sw.weak{border:2px solid var(--ink);background:repeating-linear-gradient(45deg,#bdbdbd 0 1px,#fff 1px 5px)}
.sw.learn{background:#e5e5e5}
.sw.gap{border-style:dashed;background:#fff}
.cols{display:grid;grid-template-columns:minmax(0,1.9fr) minmax(290px,.8fr);gap:16px;align-items:start}
.panel{border:1px solid var(--ink);padding:14px 16px}
.mapbox{overflow:auto;max-height:760px;border:1px solid var(--hair);background:#fcfcfc}
#mapSvg{display:block}
.nmap{cursor:pointer}
.nmap:hover rect,.nmap:hover circle{stroke-width:2}
.dth{font:600 20px/1.35 var(--serif);margin:0 0 4px;word-break:break-all}
.dmeta{font:11px var(--mono);color:var(--mid);margin-bottom:10px}
.pill{display:inline-block;font:10px var(--mono);border:1px solid var(--ink);padding:0 5px;margin-right:5px}
.pill.weak{border-width:2px}
.pill.gap{border-style:dashed;color:var(--mid)}
.pill.master{background:var(--ink);color:var(--paper)}
.kplist{margin-top:10px;max-height:320px;overflow:auto}
.kp{display:flex;gap:8px;align-items:center;border-top:1px dotted var(--hair);padding:6px 0;font-size:12.5px}
.kp .nm{flex:1}
.kp .mini{font:10px var(--mono);color:var(--mid);white-space:nowrap}
.kp .bar{width:64px;flex:none;height:5px}
.acts{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px}
.grid2{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:10px}
.gcard{border:1px solid var(--hair);padding:10px 12px;background:var(--paper);cursor:pointer}
.gcard:hover{border-color:var(--ink)}
.gcard.weak{border:1.5px solid var(--ink);background:repeating-linear-gradient(45deg,#fafafa 0 6px,#fff 6px 12px)}
.gcard.gap{border-style:dashed}
.gcard.master{border-color:var(--ink);background:#f2f2f2}
.gcard .gt{font:600 14px/1.4 var(--serif);margin-bottom:5px;display:flex;justify-content:space-between;gap:8px}
.gcard .gm{font:11px var(--mono);color:var(--mid);margin:6px 0}
.debt{border-top:1px solid var(--hair);padding:10px 0;display:flex;gap:12px;align-items:flex-start}
.debt .rank{font:600 18px var(--mono);width:28px;flex:none;color:var(--mid)}
.debt .body{flex:1;min-width:0}
.debt .body b{font:600 15px var(--serif)}
.debt .why{font:11px var(--mono);color:var(--mid);margin:3px 0}
.debt .acts{margin-top:6px}
.note{font-size:11.5px;color:var(--mid);line-height:1.7}
.empty{padding:24px;text-align:center;color:var(--mid);border:1px dashed var(--hair)}
footer{margin-top:36px;border-top:1px solid var(--ink);padding-top:12px;font-size:11.5px;color:var(--mid)}
@media(max-width:900px){.cols{grid-template-columns:1fr}.stats{grid-template-columns:repeat(2,1fr)}.wrap{padding:18px 14px}}
@media(max-width:640px){
  .wrap{padding:16px 12px 48px}
  h1{font-size:24px}
  .nav a,.btn{padding:8px 11px;min-height:34px;display:inline-flex;align-items:center;font-size:12px}
  .btn.sm{padding:8px 11px;min-height:34px;font-size:12px}
  .tabs button{padding:8px 12px;min-height:34px}
  select{padding:8px;min-height:34px}
  .stats{gap:8px}
  .stat{padding:9px 10px}.stat b{font-size:22px}
  .grid2{grid-template-columns:1fr}
  .panel{padding:12px}
  .section{overflow-x:auto}
}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div class="kicker">BFU-EXAM-REVIEW · PERSONAL KNOWLEDGE MAP</div>
  <h1>个人知识欠缺图谱</h1>
  <p class="lede">每位用户看到的都是<b>自己的</b>图谱：从本机 5 处学习记录自动汇总（六科刷题、637 张记忆卡、习概毛概冲刺考点勾选），标出已掌握、薄弱与未覆盖的知识点，并给出最该先补的清单。数据只存在本机浏览器，不上传。</p>
</header>
<nav class="nav">
  <a href="index.html">← 资料首页</a>
  <a href="quiz/xi.html">习概刷题</a><a href="quiz/mao.html">毛概刷题</a>
  <a href="quiz/stem.html">理工刷题</a><a href="ebbinghaus/index.html">艾宾浩斯</a>
  <a href="quiz/xi.html#/rush">习概冲刺</a><a href="quiz/mao.html#/rush">毛概冲刺</a>
</nav>

<div class="stats" id="stats"></div>
<div class="toolbar">
  <div class="tabs" id="subTabs"></div>
  <div class="sep"></div>
  <div class="tabs" id="viewTabs">
    <button data-v="map" class="on">知识地图</button><button data-v="grid">章节热力</button><button data-v="debt">欠缺清单</button>
  </div>
  <div class="sp"></div>
  <select id="stateFilter"><option value="all">全部状态</option><option value="weak">只看薄弱</option><option value="gap">只看未覆盖</option><option value="learn">学习中</option><option value="master">已掌握</option></select>
  <button class="btn sm" id="export">导出个人报告</button>
</div>
<div class="legend">
  <span><i class="sw master"></i>已掌握（掌握率≥80% 且无未消错题）</span>
  <span><i class="sw weak"></i>薄弱（有错题 / 正确率&lt;65% / 记忆卡反复遗忘）</span>
  <span><i class="sw learn"></i>学习中（已覆盖但未达掌握）</span>
  <span><i class="sw gap"></i>未覆盖（题、卡、冲刺均未开始）</span>
</div>

<div id="viewMap" class="cols">
  <div class="panel"><h3>知识地图 · 点击章节或科目查看详情</h3><div class="mapbox" id="mapbox"></div></div>
  <div class="panel" id="detail"></div>
</div>
<div id="viewGrid" style="display:none"></div>
<div id="viewDebt" style="display:none"></div>

<footer>
  <b>判定口径</b>：刷题「连续答对 2 次」记掌握，按每题 <code>c/w/box</code> 累计；记忆卡按艾宾浩斯 9 阶段，<code>s≥9</code> 记掌握，<code>lapses&gt;0</code> 且未掌握记薄弱；冲刺按考点勾选。<br>
  <b>欠账分</b>＝未做题×1.2＋未消错题×3＋未背卡×0.6＋未勾冲刺×0.4，按章节权重加权，用于排「先补什么」。<br>
  <b>同步</b>：换浏览器或清缓存会清零各站进度；可在各站导出 JSON 备份。本页仅读取本机 <code>xigai.v2 / maogai.v2 / bfu_stem_quiz_v1 / bfu_ebbinghaus_v1 / xigai.rush.v1 / maogai.rush.v1</code>。
</footer>
</div>
<script>window.MAPDATA=__PAYLOAD__;</script>
<script>
(function(){
"use strict";
var D=window.MAPDATA, SUBS=D.subs, CARDS=D.cards;
var LS={ebb:'bfu_ebbinghaus_v1',stem:'bfu_stem_quiz_v1'};
function read(k){try{return JSON.parse(localStorage.getItem(k)||'{}');}catch(e){return {};}}
var EB=read(LS.ebb), STEM=read(LS.stem);
if(!EB.c)EB.c={}; if(!STEM.done)STEM.done={}; if(!STEM.wrong)STEM.wrong={}; if(!STEM.ok)STEM.ok={};
var QDB={},RDB={};
SUBS.forEach(function(s){QDB[s.key]=read(s.qkey);RDB[s.key]=read(s.key+'.rush.v1');});
var CARD_BY={};
CARDS.forEach(function(c){(CARD_BY[c[1]+'|'+c[2]]=CARD_BY[c[1]+'|'+c[2]]||[]).push(c[0]);});
function esc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function pct(a,b){return b?Math.round(a/b*100):0;}
var ST={sub:'all',view:'map',state:'all',sel:null};

function qStat(s,q){
  var id=q[0], kp=q[1], tp=q[2];
  if(s.pol){
    var r=QDB[s.key].rec&&QDB[s.key].rec[id];
    return {seen:!!(r&&(r.c+r.w)>0),m:!!(r&&r.box>=2),wrong:!!(r&&r.w>0&&r.box<2),ok:r?r.c:0,no:r?r.w:0};
  }
  return {seen:!!STEM.done[id],m:!!STEM.ok[id],wrong:!!(STEM.wrong[id]&&!STEM.ok[id]),ok:STEM.ok[id]?1:0,no:STEM.wrong[id]?1:0};
}
function cardStat(id){var x=EB.c[id];return {seen:!!(x&&x.reps>0),m:!!(x&&x.s>=9),lapse:!!(x&&x.lapses>0&&x.s<9)};}
function statusOf(o){
  if(!o.seen&&!o.cSeen&&!o.rSeen)return 'gap';
  if(o.wrong||(o.attempts>=2&&pct(o.ok,o.attempts)<65)||o.cLapse)return 'weak';
  if(o.mastered>=0.8&&o.wrong===0)return 'master';
  return 'learn';
}
function agg(s,g,kp){
  var qs=kp?g.qs.filter(function(q){return q[1]===kp;}):g.qs;
  var o={total:qs.length,seen:0,m:0,wrong:0,ok:0,attempts:0,cTotal:0,cSeen:0,cM:0,cLapse:0,rTotal:0,rSeen:0,debt:0};
  qs.forEach(function(q){var x=qStat(s,q);if(x.seen)o.seen++;if(x.m)o.m++;if(x.wrong)o.wrong++;o.ok+=x.ok;o.attempts+=x.ok+x.no;});
  var cids=kp?[]:(CARD_BY[s.name+'|'+g.id]||[]);
  cids.forEach(function(id){var x=cardStat(id);o.cTotal++;if(x.seen)o.cSeen++;if(x.m)o.cM++;if(x.lapse)o.cLapse++;});
  if(!kp){
    var rc=RDB[s.key].checks||{};
    g.rush.forEach(function(r){o.rTotal++;if(rc[r[2]])o.rSeen++;});
  }
  o.acc=o.attempts?pct(o.ok,o.attempts):0;
  o.mastered=(o.total+o.cTotal+o.rTotal)?(o.m+o.cM+o.rSeen)/(o.total+o.cTotal+o.rTotal):0;
  o.debt=((o.total-o.seen)*1.2+o.wrong*3+(o.cTotal-o.cSeen)*0.6+(o.rTotal-o.rSeen)*0.4)*(g.w||1);
  o.st=statusOf({seen:o.seen>0,cSeen:o.cSeen>0,rSeen:o.rSeen>0,wrong:o.wrong>0,attempts:o.attempts,ok:o.ok,cLapse:o.cLapse>0,mastered:o.mastered});
  return o;
}
function allGroups(si){
  var s=SUBS[si];return s.groups.map(function(g){return {s:s,g:g,o:agg(s,g,null)};});
}
function allSubs(){
  return SUBS.map(function(s,i){var gs=allGroups(i),o={total:0,seen:0,m:0,wrong:0,gap:0,weak:0,learn:0,master:0,debt:0};
    gs.forEach(function(x){o.total+=x.g.qs.length;o.seen+=x.o.seen;o.m+=x.o.m;o.wrong+=x.o.wrong;o.debt+=x.o.debt;o[x.o.st]++;});
    return {s:s,gs:gs,o:o};});
}
function statBar(){
  var a=allSubs(),t={g:0,m:0,w:0,l:0,empty:0,seen:0};
  a.forEach(function(x){t.g+=x.gs.length;t.m+=x.o.master;t.w+=x.o.weak;t.l+=x.o.learn;t.empty+=x.o.gap;t.seen+=x.o.seen;});
  document.getElementById('stats').innerHTML=
    '<div class="stat"><b>'+t.g+'</b><span>知识单元（6 科 / 章节与主题）</span></div>'+
    '<div class="stat"><b>'+t.m+'</b><span>已掌握</span></div>'+
    '<div class="stat"><b>'+t.w+'</b><span>薄弱待补</span></div>'+
    '<div class="stat"><b>'+t.l+'</b><span>学习中</span></div>'+
    '<div class="stat"><b>'+t.empty+'</b><span>未覆盖</span></div>';
}
function subTabs(){
  var h='<button data-s="all" class="'+(ST.sub==='all'?'on':'')+'">全部六科</button>';
  SUBS.forEach(function(s,i){h+='<button data-s="'+i+'" class="'+(ST.sub===''+i?'on':'')+'">'+esc(s.name)+'</button>';});
  document.getElementById('subTabs').innerHTML=h;
}
function vis(o){return ST.state==='all'||o.st===ST.state;}
function link(h,t,cls){return '<a class="btn '+(cls||'')+' sm" href="'+esc(h)+'">'+esc(t)+' →</a>';}

function drawMap(){
  var list=ST.sub==='all'?SUBS.map(function(_,i){return i;}):[+ST.sub];
  var W=860,BX=96,SX=170,GX=300,GW=540,rowH=32,padT=46;
  var rows=[];
  list.forEach(function(si){
    var a=allSubs()[si],gs=a.gs.filter(function(x){return vis(x.o);});
    if(!gs.length)return;
    rows.push({si:si,a:a,gs:gs});
  });
  if(!rows.length){document.getElementById('mapbox').innerHTML='<div class="empty">当前筛选下没有知识单元。</div>';return;}
  var Y=padT, nodes=[],edges=[],mids=[];
  rows.forEach(function(r){mids.push(Y+(r.gs.length*rowH)/2);Y+=r.gs.length*rowH+18;});
  var H=Y+16;
  edges.push('<line x1="'+BX+'" y1="26" x2="'+BX+'" y2="'+mids[mids.length-1]+'" stroke="#999" stroke-width="1.5"/>');
  nodes.push('<circle cx="'+BX+'" cy="26" r="7" fill="#111"/><text x="'+(BX+14)+'" y="30" class="mm" font-size="12" font-weight="600">我的复习全局</text>');
  Y=padT;
  rows.forEach(function(r,ri){
    var top=Y, mid=mids[ri], sw=110,sh=58;
    Y=top+r.gs.length*rowH+18;
    var sf=r.a.o.weak?'url(#hatch)':(r.a.o.master>0.6?'#111':'#fff');
    var sc=sf==='#111'?'#fff':'#111';
    edges.push('<line x1="'+BX+'" y1="'+mid+'" x2="'+SX+'" y2="'+mid+'" stroke="#999" stroke-width="1.5"/>');
    nodes.push('<g class="nmap" data-sel="s'+r.si+'"><rect x="'+SX+'" y="'+(mid-sh/2)+'" width="'+sw+'" height="'+sh+'" fill="'+sf+'" stroke="#111" stroke-width="'+(ST.sel==='s'+r.si?'3':'1.5')+'"/>'+
      '<text x="'+(SX+sw/2)+'" y="'+(mid-3)+'" text-anchor="middle" class="mt" font-size="15" font-weight="600" fill="'+sc+'">'+esc(r.a.s.name)+'</text>'+
      '<text x="'+(SX+sw/2)+'" y="'+(mid+15)+'" text-anchor="middle" class="mm" font-size="10" fill="'+sc+'">薄弱 '+r.a.o.weak+' · 缺口 '+r.a.o.gap+'</text></g>');
    r.gs.forEach(function(x,i){
      var gy=top+i*rowH,o=x.o,g=x.g;
      var fill=o.st==='master'?'#111':o.st==='weak'?'url(#hatch)':o.st==='learn'?'#e6e6e6':'#fff';
      var fg=(o.st==='master')?'#fff':'#111';
      var dash=o.st==='gap'?' stroke-dasharray="4 3"':'';
      var sw2=(ST.sel==='g'+r.si+'|'+g.id)?'3':(o.st==='weak'?'2':'1');
      edges.push('<path d="M'+(SX+sw)+','+mid+' C'+(SX+sw+24)+','+mid+' '+(GX-24)+','+(gy+12)+' '+GX+','+(gy+12)+'" fill="none" stroke="#d8d8d8" stroke-width="1"/>');
      var label=(g.short||g.name).slice(0,16);
      var p=Math.round(o.mastered*100);
      nodes.push('<g class="nmap" data-sel="g'+r.si+'|'+esc(g.id)+'">'+
        '<rect x="'+GX+'" y="'+gy+'" width="'+GW+'" height="24" fill="'+fill+'" stroke="#111" stroke-width="'+sw2+'"'+dash+'/>'+
        '<text x="'+(GX+8)+'" y="'+(gy+16)+'" class="mt" font-size="12" fill="'+fg+'">'+esc(label)+'</text>'+
        '<text x="'+(GX+GW-172)+'" y="'+(gy+16)+'" class="mm" font-size="10" fill="'+fg+'">题'+o.seen+'/'+o.total+' · 卡'+o.cSeen+'/'+o.cTotal+(o.rTotal?' · 冲'+o.rSeen+'/'+o.rTotal:'')+'</text>'+
        '<rect x="'+(GX+GW-44)+'" y="'+(gy+7)+'" width="36" height="10" fill="'+(o.st==='master'?'#333':'#fff')+'" stroke="'+fg+'" stroke-width="0.8"/>'+
        '<rect x="'+(GX+GW-44)+'" y="'+(gy+7)+'" width="'+(36*p/100)+'" height="10" fill="'+(o.st==='master'?'#fff':'#111')+'"/>'+
        '</g>');
    });
  });
  document.getElementById('mapbox').innerHTML='<svg id="mapSvg" style="width:100%;height:auto;display:block" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="xMinYMin meet">'+
    '<style>.mt{font-family:"PingFang SC","Microsoft YaHei",sans-serif}.mm{font-family:Consolas,monospace}</style>'+
    '<defs><pattern id="hatch" width="6" height="6" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">'+
    '<rect width="6" height="6" fill="#fff"/><line x1="0" y1="0" x2="0" y2="6" stroke="#bdbdbd" stroke-width="1"/></pattern></defs>'+
    edges.join('')+nodes.join('')+'</svg>';
}
function detail(si,gid){
  var box=document.getElementById('detail');
  if(ST.sel&&ST.sel.charAt(0)==='s'){
    si=+ST.sel.slice(1);gid=null;
  }else if(ST.sel&&ST.sel.charAt(0)==='g'){
    var p=ST.sel.slice(1).split('|');si=+p[0];gid=p.slice(1).join('|');
  }
  if(si==null){box.innerHTML='<div class="empty">点击左侧地图中的科目或章节，查看欠缺明细。</div>';return;}
  var s=SUBS[si];
  if(!gid){
    var gs=allSubs()[si].gs.slice().sort(function(a,b){return b.o.debt-a.o.debt;});
    var h='<div class="dth">'+esc(s.name)+' · 章节欠缺排序</div><div class="dmeta">按欠账分排序 · 点章节名看考点明细</div>';
    h+='<div class="kplist">';
    gs.forEach(function(x){
      var o=x.o,g=x.g;
      h+='<div class="kp"><span class="pill '+o.st+'">'+o.st+'</span><span class="nm"><a href="#" data-pick="g'+si+'|'+esc(g.id)+'">'+esc(g.name)+'</a></span>'+
         '<span class="mini">错'+o.wrong+' · 未做'+(o.total-o.seen)+' · 卡'+(o.cTotal-o.cSeen)+' · 债'+Math.round(o.debt)+'</span></div>';
    });
    h+='</div><div class="acts">'+link(s.quiz,'去本科刷题','solid')+(s.rushUrl?link(s.rushUrl,'站内置冲刺'):'')+'</div>';
    box.innerHTML=h;return;
  }
  var grp=s.groups.filter(function(x){return x.id===gid;})[0];if(!grp){box.innerHTML='';return;}
  var o=agg(s,grp,null);
  var h='<div class="dth">'+esc(grp.name)+'</div>';
  h+='<div class="dmeta"><span class="pill '+o.st+'">'+o.st+'</span>权重 '+grp.w+' · 题 '+o.seen+'/'+o.total+'（掌握 '+o.m+'，错题 '+o.wrong+'，正确率 '+o.acc+'%）· 卡 '+o.cSeen+'/'+o.cTotal+' · 冲刺 '+o.rSeen+'/'+o.rTotal+' · 欠账 '+Math.round(o.debt)+'</div>';
  h+='<div class="bar"><i class="'+(o.st==='weak'?'weak':'')+'" style="width:'+Math.round(o.mastered*100)+'%"></i></div>';
  if(grp.rush.length){
    var rc=RDB[s.key].checks||{};
    h+='<h3 style="margin-top:14px">冲刺考点勾选（'+o.rSeen+' / '+o.rTotal+'）</h3>';
    grp.rush.forEach(function(r){h+='<div class="kp" style="font-size:12px"><span class="pill '+(rc[r[2]]?'master':'gap')+'">'+esc(r[0])+'</span><span class="nm">'+esc(r[1])+'</span></div>';});
  }
  if(grp.kps.length){
    h+='<h3 style="margin-top:14px">考点掌握度</h3><div class="kplist">';
    grp.kps.forEach(function(kp){
      var ko=agg(s,grp,kp.id);
      h+='<div class="kp"><span class="pill '+ko.st+'">'+ko.st+'</span><span class="nm">'+esc(kp.name)+'</span>'+
         '<span class="mini">'+ko.seen+'/'+ko.total+' · 错'+ko.wrong+'</span><span class="bar"><i class="'+(ko.st==='weak'?'weak':'')+'" style="width:'+Math.round(ko.mastered*100)+'%"></i></span></div>';
    });
    h+='</div>';
  }
  var acts='';
  if(s.pol){
    if(grp.id==='intro'){acts+=link(s.rushUrl,'去冲刺页勾选导论要点','solid');}
    else{
      acts+=link(s.quiz+'#/ch/'+String(grp.id),'本章速记');
      acts+=link(s.quiz+'#/drill/'+grp.id+'?m=todo&o=shuffle','只刷未掌握','solid');
      if(o.wrong)acts+=link(s.quiz+'#/drill/'+grp.id+'?m=wrong&o=shuffle','错题 '+o.wrong);
      acts+=link(s.rushUrl,'冲刺页');
    }
  }else{
    acts+=link(s.quiz,'去理工刷题','solid');
    acts+=link('ebbinghaus/index.html','记忆卡');
  }
  if(o.cTotal)acts+=link('ebbinghaus/index.html','记忆卡 '+o.cSeen+'/'+o.cTotal);
  h+='<div class="acts">'+acts+'</div>';
  box.innerHTML=h;
}

function drawGrid(){
  var list=ST.sub==='all'?SUBS.map(function(_,i){return i;}):[+ST.sub];
  var h='';
  list.forEach(function(si){
    var a=allSubs()[si],gs=a.gs.filter(function(x){return vis(x.o);});
    if(!gs.length)return;
    h+='<h2>'+esc(a.s.name)+' <span class="dmeta">薄弱 '+a.o.weak+' · 未覆盖 '+a.o.gap+' · 已掌握 '+a.o.master+'</span></h2>';
    h+='<div class="grid2">';
    gs.forEach(function(x){var o=x.o,g=x.g;
      h+='<div class="gcard '+o.st+'" data-grid="g'+si+'|'+esc(g.id)+'"><div class="gt"><span>'+esc(g.name)+'</span><span class="pill '+o.st+'">'+o.st+'</span></div>'+
         '<div class="bar"><i class="'+(o.st==='weak'?'weak':'')+'" style="width:'+Math.round(o.mastered*100)+'%"></i></div>'+
         '<div class="gm">题 '+o.seen+'/'+o.total+' · 错 '+o.wrong+' · 卡 '+o.cSeen+'/'+o.cTotal+(o.rTotal?' · 冲刺 '+o.rSeen+'/'+o.rTotal:'')+' · 债 '+Math.round(o.debt)+'</div></div>';
    });
    h+='</div>';
  });
  document.getElementById('viewGrid').innerHTML=h||'<div class="empty">当前筛选下没有知识单元。</div>';
}
function drawDebt(){
  var arr=[];
  SUBS.forEach(function(s,si){allGroups(si).forEach(function(x){if(vis(x.o)&&x.o.debt>0)arr.push(x);});});
  arr.sort(function(a,b){return b.o.debt-a.o.debt;});
  if(!arr.length){document.getElementById('viewDebt').innerHTML='<div class="empty">当前筛选下没有欠账。</div>';return;}
  var h='<h2>先补这些 · 按欠账分排序（共 '+arr.length+' 项）</h2><p class="note">欠账分＝未做题×1.2＋未消错题×3＋未背卡×0.6＋未勾冲刺×0.4，按章节权重加权。薄弱与未覆盖优先。</p>';
  arr.slice(0,30).forEach(function(x,i){
    var o=x.o,g=x.g,s=x.s;
    var why=[];if(o.wrong)why.push('未消错题 '+o.wrong);if(o.total-o.seen)why.push('未做题 '+(o.total-o.seen));
    if(o.cTotal-o.cSeen)why.push('未背卡 '+(o.cTotal-o.cSeen));if(o.rTotal-o.rSeen)why.push('未勾冲刺 '+(o.rTotal-o.rSeen));
    h+='<div class="debt"><div class="rank">'+(i+1<10?'0':'')+(i+1)+'</div><div class="body">'+
       '<b>'+esc(s.name)+' · '+esc(g.name)+'</b> <span class="pill '+o.st+'">'+o.st+'</span>'+
       '<div class="why">欠账 '+Math.round(o.debt)+' · '+why.join(' · ')+'</div><div class="acts">';
    if(s.pol){
      if(g.id==='intro')h+=link(s.rushUrl,'去冲刺页勾选导论要点','solid');
      else{h+=link(s.quiz+'#/ch/'+g.id,'看本章')+link(s.quiz+'#/drill/'+g.id+'?m=todo&o=shuffle','只刷未掌握','solid');if(o.wrong)h+=link(s.quiz+'#/drill/'+g.id+'?m=wrong&o=shuffle','错题重练');}
    }
    else h+=link(s.quiz,'去本科刷题','solid');
    if(o.cTotal)h+=link('ebbinghaus/index.html','背记忆卡');
    h+='</div></div></div>';
  });
  document.getElementById('viewDebt').innerHTML=h;
}
function render(){
  statBar();subTabs();
  var showMap=ST.view==='map';
  document.getElementById('viewMap').style.display=showMap?'grid':'none';
  document.getElementById('viewGrid').style.display=ST.view==='grid'?'block':'none';
  document.getElementById('viewDebt').style.display=ST.view==='debt'?'block':'none';
  if(showMap){drawMap();detail();}else if(ST.view==='grid')drawGrid();else drawDebt();
}
function exportReport(){
  var a=allSubs(),rows=[['科目','章节/主题','状态','题已做','题总数','掌握题','错题','正确率%','卡已背','卡总数','冲刺已勾','冲刺总数','欠账分']];
  a.forEach(function(x){x.gs.forEach(function(y){var o=y.o,g=y.g;rows.push([x.s.name,g.name,o.st,o.seen,o.total,o.m,o.wrong,o.acc,o.cSeen,o.cTotal,o.rSeen,o.rTotal,Math.round(o.debt)]);});});
  var txt=rows.map(function(r){return r.map(function(c){return '"'+String(c).replace(/"/g,'""')+'"';}).join(',');}).join('\n');
  var blob=new Blob(['\ufeff'+txt],{type:'text/csv;charset=utf-8'});
  var a2=document.createElement('a');a2.href=URL.createObjectURL(blob);a2.download='bfu-knowledge-map-report.csv';a2.click();
}
document.getElementById('subTabs').addEventListener('click',function(e){
  var b=e.target.closest('button[data-s]');if(!b)return;ST.sub=b.getAttribute('data-s');ST.sel=null;render();
});
document.getElementById('viewTabs').addEventListener('click',function(e){
  var b=e.target.closest('button[data-v]');if(!b)return;ST.view=b.getAttribute('data-v');
  document.querySelectorAll('#viewTabs button').forEach(function(x){x.classList.toggle('on',x===b);});render();
});
document.getElementById('stateFilter').addEventListener('change',function(e){ST.state=e.target.value;ST.sel=null;render();});
document.getElementById('export').addEventListener('click',exportReport);
document.getElementById('mapbox').addEventListener('click',function(e){
  var n=e.target.closest('[data-sel]');if(!n)return;ST.sel=n.getAttribute('data-sel');detail();
});
document.getElementById('detail').addEventListener('click',function(e){
  var n=e.target.closest('[data-pick]');if(!n)return;e.preventDefault();ST.sel=n.getAttribute('data-pick');detail();
});
document.getElementById('viewGrid').addEventListener('click',function(e){
  var n=e.target.closest('[data-grid]');if(!n)return;ST.sel=n.getAttribute('data-grid');ST.view='map';
  document.querySelectorAll('#viewTabs button').forEach(function(x){x.classList.toggle('on',x.getAttribute('data-v')==='map');});render();
});
render();
})();
</script>
</body>
</html>
"""

out = HTML.replace("__PAYLOAD__", payload)
p = ROOT / "map.html"
p.write_text(out, encoding="utf-8")
print("wrote", p, len(out.encode("utf-8")), "bytes",
      "subs", [(s["name"], len(s["groups"])) for s in subs],
      "cards", len(cards_out))
