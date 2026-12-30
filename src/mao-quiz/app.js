/* 黑白刷题引擎 v2：选择 / 判断 / 填空 / 排序 / 连线 / 主动回忆 / 材料分析 */
(function () {
"use strict";

var SITE = window.SITE || { key: "quiz", name: "刷题", edition: "分章复习", weights: {} };
var CH = window.CH || [], QB = window.QB || [];
var LS = SITE.key + ".v2", SS = SITE.key + ".sess.v2";
var KEYS = ["A", "B", "C", "D", "E", "F"];
var TN = { single: "单选", multi: "多选", tf: "判断", fill: "填空", order: "排序", match: "连线", recall: "主动回忆" };
var DB = { rec: {} };
try {
  var raw = localStorage.getItem(LS);
  if (!raw && SITE.legacy) raw = localStorage.getItem(SITE.legacy);
  if (raw) DB = JSON.parse(raw);
} catch (e) {}
if (!DB.rec) DB.rec = {};
function save() { try { localStorage.setItem(LS, JSON.stringify(DB)); } catch (e) {} }
function rec(id) { if (!DB.rec[id]) DB.rec[id] = { c: 0, w: 0, box: 0, ts: 0 }; return DB.rec[id]; }
function esc(s) { return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;"); }
function fmt(s) { return esc(s).replace(/\*([^*]+)\*/g, "<b>$1</b>").replace(/\n/g, "<br>"); }
function qs(s, r) { return (r || document).querySelector(s); }
function qsa(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
function pct(a, b) { return b ? Math.round(a / b * 100) : 0; }
function norm(s) { return String(s == null ? "" : s).replace(/[\s　，。、；：？！“”‘’「」『』（）()《》〈〉·—_\-]/g, "").toLowerCase(); }
function sameSet(a, b) { return a.slice().sort().join(",") === b.slice().sort().join(","); }
function hashStr(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
function seeded(n, seed) { var a = [], i; for (i = 0; i < n; i++) a.push(i); seed = seed || 7; for (i = n - 1; i > 0; i--) { seed = (Math.imul(seed, 1103515245) + 12345) >>> 0; var j = seed % (i + 1), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
var QID = Object.create(null), CHMAP = Object.create(null);
QB.forEach(function (q) { QID[q.i] = q; }); CH.forEach(function (c) { CHMAP[c.n] = c; });
function weight(c) { return (c && c.w) || SITE.weights[c && c.n] || 1; }
function cLabel(n) { var c = CHMAP[n]; return c && c.label ? c.label : "第 " + n + " 章"; }
function weightName(c) { var w = weight(c); return w >= 4 ? "核心" : w >= 3 ? "重点" : w >= 2 ? "常规" : "基础"; }
function chQs(n) { return QB.filter(function (q) { return q.c === n; }); }
function chStat(n) {
  var list = chQs(n), m = 0, w = 0, done = 0;
  list.forEach(function (q) { var r = DB.rec[q.i]; if (!r) return; if (r.box >= 2) m++; if (r.w > 0) w++; if (r.c + r.w > 0) done++; });
  return { total: list.length, mastered: m, wrong: w, done: done };
}
function overall() {
  var t = QB.length, m = 0, w = 0, c = 0, at = 0, d = 0;
  QB.forEach(function (q) { var r = DB.rec[q.i]; if (!r) return; if (r.box >= 2) m++; if (r.w > 0) w++; c += r.c; at += r.c + r.w; if (r.c + r.w) d++; });
  return { total: t, mastered: m, wrong: w, acc: pct(c, at), attempts: at, done: d };
}
function typeCount(n) { var o = {}; chQs(n).forEach(function (q) { o[q.t] = (o[q.t] || 0) + 1; }); return o; }

/* 相似题：考点 + 标签 + 措辞 + 不同题型；优先未掌握题 */
function grams(q) {
  if (q._g) return q._g;
  var t = String(q.q || "") + String(q.e || q.a || "").slice(0, 120), set = Object.create(null), n = 0;
  for (var i = 0; i < t.length - 1; i++) { var g = t.substr(i, 2); if (/[\s，。、（）「」：；？！—·_]/.test(g)) continue; if (!set[g]) { set[g] = 1; n++; } }
  q._g = { set: set, n: n }; return q._g;
}
function gramSim(a, b) { var A = grams(a), B = grams(b); if (!A.n || !B.n) return 0; var small = A.n < B.n ? A : B, big = A.n < B.n ? B : A, hit = 0; for (var k in small.set) if (big.set[k]) hit++; return hit / Math.sqrt(A.n * B.n); }
function simScore(a, b) {
  if (a.i === b.i) return -1;
  var s = 0; if (a.k && a.k === b.k) s += 6; if (a.c === b.c) s += 1; if (a.t !== b.t) s += 1.4;
  var gb = {}; (b.g || []).forEach(function (t) { gb[t] = 1; }); (a.g || []).forEach(function (t) { if (gb[t]) s += 2; });
  s += gramSim(a, b) * 4;
  var r = DB.rec[b.i]; if (!r || r.box === 0) s += 1.5; else if (r.box < 2) s += .8; if (r && r.w > 0) s += 1;
  return s;
}
function similar(q, n) {
  n = n || 3;
  var scored = QB.map(function (x) { return { q: x, s: simScore(q, x) }; }).filter(function (x) { return x.s > 0; }).sort(function (a, b) { return b.s - a.s; });
  var out = [], i, r;
  for (i = 0; i < scored.length && out.length < n; i++) { r = DB.rec[scored[i].q.i]; if (r && r.box >= 2) continue; out.push(scored[i].q); }
  for (i = 0; i < scored.length && out.length < n; i++) if (out.indexOf(scored[i].q) < 0) out.push(scored[i].q);
  return out;
}

var S = null, curPick = [], curOrder = [];
function sessKey() { return location.hash || "#/"; }
function newSession(ids, title, key) { S = { ids: ids.slice(), pos: 0, ans: [], rq: {}, title: title, key: key || sessKey() }; saveSess(); }
function saveSess() { try { sessionStorage.setItem(SS, JSON.stringify(S)); } catch (e) {} }
function loadSess(key) { try { var s = JSON.parse(sessionStorage.getItem(SS) || "null"); if (s && s.key === key && s.ids && s.pos < s.ids.length) { if (!s.rq) s.rq = {}; return s; } } catch (e) {} return null; }
function startCustom(ids, title, hash) { if (!ids || !ids.length) return; newSession(ids, title, hash); location.hash = hash; }
function parseHash() {
  var h = (location.hash || "#/").slice(1), ix = h.indexOf("?"), path = ix >= 0 ? h.slice(0, ix) : h, qstr = ix >= 0 ? h.slice(ix + 1) : "", q = {};
  qstr.split("&").forEach(function (kv) { if (!kv) return; var p = kv.split("="); q[p[0]] = decodeURIComponent(p[1] || ""); });
  return { parts: path.split("/").filter(Boolean), q: q };
}
var app = qs("#app");
function tab(name) { qsa(".tabs a").forEach(function (a) { a.classList.toggle("on", a.getAttribute("data-tab") === name); }); }
function render() {
  var ph = parseHash(), p = ph.parts, qq = ph.q; window.scrollTo(0, 0);
  if (!p.length) return renderHome();
  if (p[0] === "ch" && p[1]) return renderChapter(+p[1]);
  if (p[0] === "drill" && p[1]) return renderDrill(p[1], qq);
  if (p[0] === "mix") return renderMix(qq);
  if (p[0] === "wrong") return renderWrong();
  if (p[0] === "stats") return renderStats();
  location.hash = "#/";
}

function renderHome() {
  tab("ch"); var o = overall(), types = {};
  QB.forEach(function (q) { types[q.t] = (types[q.t] || 0) + 1; });
  var h = '<section class="page"><div class="hero"><div class="num">' + esc(SITE.edition) + " · " + CH.length + " 个单元</div>";
  h += "<h1>先回忆，再核对；错了换个题型继续问。</h1>";
  h += '<p class="lede">题量按章节权重分配，不再平均用力。选择、填空、排序、连线和主动回忆交叉出现；答错后推荐同考点不同题型，并把原题排到本轮末尾再见一次。</p></div>';
  h += '<div class="stats"><div><b>' + o.total + '</b><span>题目总数</span></div><div><b>' + o.mastered + '</b><span>已掌握</span></div><div><b>' + o.wrong + '</b><span>错过的题</span></div><div><b>' + (o.attempts ? o.acc + "%" : "—") + '</b><span>总正确率</span></div></div>';
  h += '<div class="acts mixbar"><a class="btn solid" href="#/mix?n=30">按重点混合 30 题</a><a class="btn" href="#/mix?n=15&amp;active=1">记忆强化 15 题</a><span class="small">核心章节出现概率更高</span></div>';
  h += '<div class="typeline">' + Object.keys(TN).filter(function (t) { return types[t]; }).map(function (t) { return "<span>" + TN[t] + " " + types[t] + "</span>"; }).join("") + "</div>";
  h += "<h2>章节</h2><div class=\"list\">";
  CH.forEach(function (c) { var st = chStat(c.n), p = pct(st.mastered, st.total); h += '<a class="row" href="#/ch/' + c.n + '"><span class="idx">' + (c.n < 10 ? "0" : "") + c.n + '</span><span class="tt"><b>' + esc(c.t) + '</b><em>' + esc(c.s) + '</em></span><span class="priority p' + weight(c) + '">' + weightName(c) + '</span><span class="pg">' + st.total + ' 题 · ' + st.mastered + " 掌握</span>" + '<span class="bar"><i style="width:' + p + '%"></i></span></a>'; });
  h += "</div></section>"; app.innerHTML = h;
}

function renderChapter(n) {
  tab("ch"); var c = CHMAP[n]; if (!c) { location.hash = "#/"; return; }
  var st = chStat(n), tc = typeCount(n);
  var h = '<section class="page"><div class="kicker">第 ' + n + " 章 · " + weightName(c) + " · " + st.total + ' 题</div><h1>' + esc(c.t) + '</h1><p class="lede">' + fmt(c.core) + "</p><h2>怎么记</h2>";
  (c.tricks || []).forEach(function (t) { h += '<div class="trick"><div class="mouth">' + esc(t.m) + '</div>'; if (t.g) h += '<div class="gloss">' + fmt(t.g) + '</div>'; if (t.list) { h += "<ol>"; t.list.forEach(function (li) { h += "<li>" + fmt(li) + "</li>"; }); h += "</ol>"; } if (t.note) h += '<div class="note"><em>易混 / 判分点</em>' + fmt(t.note) + "</div>"; h += "</div>"; });
  h += "<h2>开始刷</h2><div class=\"acts\" style=\"margin-top:0\"><a class=\"btn solid\" href=\"#/drill/" + n + '?m=all&amp;o=shuffle">全部 ' + st.total + ' 题 · 乱序</a><a class="btn" href="#/drill/' + n + '?m=all&amp;o=seq">按顺序</a><a class="btn" href="#/drill/' + n + '?m=active&amp;o=shuffle">记忆强化</a>';
  if (st.done > st.mastered) h += '<a class="btn" href="#/drill/' + n + '?m=todo&amp;o=shuffle">只刷未掌握</a>';
  if (st.wrong) h += '<a class="btn ghost" href="#/drill/' + n + '?m=wrong&amp;o=shuffle">错过的 ' + st.wrong + "</a>";
  h += '</div><div class="typeline chapter-types">';
  Object.keys(TN).forEach(function (t) { if (tc[t]) h += '<a href="#/drill/' + n + "?m=type&amp;t=" + t + '">' + TN[t] + " " + tc[t] + "</a>"; });
  h += '</div><p class="small" style="margin-top:16px">客观题自动判分；简答与材料题先写再对答案，由你按得分点自评。连续答对 2 次记为掌握。</p><div class="acts"><a class="btn ghost" href="#/">← 回到章节</a></div></section>';
  app.innerHTML = h;
}

function renderDrill(n, qq) {
  tab("ch"); var key = sessKey(), old = loadSess(key);
  if (old) S = old;
  else {
    var base;
    if (n === "wrong") base = QB.filter(function (q) { var r = DB.rec[q.i]; return r && r.w > 0 && r.box < 2; });
    else base = chQs(+n);
    var mode = qq.m || "all";
    if (mode === "todo") base = base.filter(function (q) { var r = DB.rec[q.i]; return !r || r.box < 2; });
    if (mode === "wrong") base = base.filter(function (q) { var r = DB.rec[q.i]; return r && r.w > 0; });
    if (mode === "active") base = base.filter(function (q) { return ["fill", "order", "match", "recall"].indexOf(q.t) >= 0; });
    if (mode === "type") base = base.filter(function (q) { return q.t === qq.t; });
    var ids = base.map(function (q) { return q.i; }); if (qq.o !== "seq") ids = shuffle(ids);
    if (!ids.length) { app.innerHTML = '<section class="page"><div class="empty">这一组没有题目。</div><div class="acts"><a class="btn" href="#/ch/' + n + '">返回</a></div></section>'; return; }
    newSession(ids, CHMAP[+n] ? CHMAP[+n].t : "错题重练", key);
  }
  drawQ();
}
function renderMix(qq) {
  tab("ch"); var key = sessKey(), old = loadSess(key); if (old) { S = old; return drawQ(); }
  var n = Math.max(5, Math.min(60, +(qq.n || 30))), active = qq.active === "1";
  var pool = QB.filter(function (q) { return !active || ["fill", "order", "match", "recall"].indexOf(q.t) >= 0; });
  var bag = []; pool.forEach(function (q) { var w = weight(CHMAP[q.c]); for (var i = 0; i < w; i++) bag.push(q); });
  bag = shuffle(bag); var ids = [];
  for (var i = 0; i < bag.length && ids.length < n; i++) if (ids.indexOf(bag[i].i) < 0) ids.push(bag[i].i);
  newSession(ids, active ? "记忆强化混合" : "按重点混合", key); drawQ();
}

function orderOf(q) { return q.t === "tf" ? [0, 1] : seeded(q.o.length, hashStr(q.i)); }
function labelOf(q, orig) { return KEYS[orderOf(q).indexOf(orig)]; }
function remapLetters(q, text) {
  if (!q.o) return text;
  var ord = orderOf(q), map = {}; for (var i = 0; i < ord.length; i++) map[KEYS[ord[i]]] = KEYS[i];
  return String(text == null ? "" : text).replace(/(^|[^A-Za-z])([A-F])(?=[^A-Za-z]|$)/g, function (m, pre, ch) { return map[ch] ? pre + map[ch] : m; });
}
function answerText(q, remap) {
  if (["single", "multi", "tf"].indexOf(q.t) >= 0) { var a = Array.isArray(q.a) ? q.a : [q.a]; return a.map(function (i) { return labelOf(q, i) + " " + q.o[i]; }).join("；"); }
  if (q.t === "fill") return q.a.map(function (x, i) { return (q.a.length > 1 ? (i + 1) + "." : "") + x[0]; }).join("；");
  if (q.t === "order") return q.items.join(" → ");
  if (q.t === "match") return q.pairs.map(function (p) { return p[0] + "＝" + p[1]; }).join("；");
  return q.a;
}
function stem(q) { return '<div class="stem"><span class="tag">' + (TN[q.t] || q.t) + '</span>' + fmt(q.q) + "</div>"; }
function drawQ() {
  tab("ch"); var q = QID[S.ids[S.pos]]; if (!q) return drawResult(); curPick = []; curOrder = [];
  var h = '<section class="page"><div class="qhead"><a href="#/ch/' + q.c + '" class="back">← 第 ' + q.c + ' 章</a><span class="prog"><i>' + (S.pos + 1) + "</i> / " + S.ids.length + "</span></div>";
  if (q.material) h += '<div class="material"><em>材料</em>' + fmt(q.material) + "</div>";
  h += stem(q);
  if (["single", "multi", "tf"].indexOf(q.t) >= 0) {
    h += '<div id="opts">'; orderOf(q).forEach(function (oi, pos) { h += '<button class="opt" data-i="' + oi + '"><span class="k">' + KEYS[pos] + '</span><span class="v">' + fmt(q.o[oi]) + "</span></button>"; }); h += "</div>";
  } else if (q.t === "fill") {
    var parts = q.q.split("____"); h += '<div class="fillbox"><div class="fillhint">按空格顺序填写，序号与答案一一对应。</div>';
    for (var i = 0; i < q.a.length; i++) h += '<label class="blankrow"><span>' + (i + 1) + '</span><input class="blank" autocomplete="off" placeholder="填写第 ' + (i + 1) + ' 空"></label>';
    h += "</div>";
  } else if (q.t === "order") {
    h += '<div id="seqchosen" class="seqchosen"><span class="small">点击下方条目，排出正确顺序。</span></div><div id="seqpool" class="seqpool">';
    seeded(q.items.length, hashStr(q.i + "order")).forEach(function (oi) { h += '<button class="seqitem" data-seq="' + oi + '">' + fmt(q.items[oi]) + "</button>"; }); h += '</div><button class="btn ghost sm" id="seqreset">重排</button>';
  } else if (q.t === "match") {
    var rights = seeded(q.pairs.length, hashStr(q.i + "match")); h += '<div class="matchbox">';
    q.pairs.forEach(function (p, i) { h += '<div class="matchrow"><span>' + fmt(p[0]) + '</span><select class="matchsel" data-row="' + i + '"><option value="-1">选择对应项</option>'; rights.forEach(function (ri) { h += '<option value="' + ri + '">' + esc(q.pairs[ri][1]) + "</option>"; }); h += "</select></div>"; }); h += "</div>";
  } else if (q.t === "recall") {
    h += '<textarea id="recalltext" class="recalltext" rows="7" placeholder="先凭记忆写。不要先翻答案；写出关键词和逻辑即可。"></textarea>';
  }
  h += '<div class="acts" id="qacts">';
  if (["single", "tf"].indexOf(q.t) >= 0) h += '<span class="small">点选项即判题 · 键盘 1–4 也可选</span>';
  else if (q.t === "recall") h += '<button class="btn solid" id="go">写完，核对得分点</button>';
  else h += '<button class="btn solid" id="go">确定</button>';
  h += '<span class="sp"></span><button class="btn ghost" id="dunno">不会，看答案</button></div><div id="after"></div></section>';
  app.innerHTML = h;
  var go = qs("#go"); if (go) go.addEventListener("click", function () { goSubmit(q); });
  qs("#dunno").addEventListener("click", function () { if (q.t === "recall") showRecall(q, true); else submit(q, [-1]); });
  var reset = qs("#seqreset"); if (reset) reset.addEventListener("click", function () { curOrder = []; qsa("[data-seq]").forEach(function (b) { b.disabled = false; }); drawSeq(q); });
  var first = qs(".blank"); if (first) first.focus();
}
function drawSeq(q) {
  var box = qs("#seqchosen"); if (!box) return;
  box.innerHTML = curOrder.length ? "<ol>" + curOrder.map(function (i) { return "<li>" + fmt(q.items[i]) + "</li>"; }).join("") + "</ol>" : '<span class="small">点击下方条目，排出正确顺序。</span>';
}
function goSubmit(q) {
  if (q.t === "multi") { if (curPick.length) submit(q, curPick.slice()); }
  else if (q.t === "fill") submit(q, qsa(".blank").map(function (x) { return x.value; }));
  else if (q.t === "order") { if (curOrder.length === q.items.length) submit(q, curOrder.slice()); }
  else if (q.t === "match") submit(q, qsa(".matchsel").map(function (x) { return +x.value; }));
  else if (q.t === "recall") showRecall(q, false);
}
function showRecall(q, gaveUp) {
  var text = qs("#recalltext") ? qs("#recalltext").value : "";
  var points = q.points || [], hit = points.filter(function (p) { return norm(text).indexOf(norm(p)) >= 0; });
  var h = '<div class="model"><em>参考答案</em>' + fmt(q.a) + "</div>";
  if (points.length) h += '<div class="points"><b>得分点命中 ' + hit.length + "/" + points.length + '</b><div>' + points.map(function (p) { return '<span class="' + (hit.indexOf(p) >= 0 ? "hit" : "") + '">' + (hit.indexOf(p) >= 0 ? "✓ " : "○ ") + esc(p) + "</span>"; }).join("") + '</div></div><p class="small">关键词检测只帮你核对漏项，不代替老师评分。请按完整表述自评。</p>';
  qs("#after").innerHTML = h;
  qs("#qacts").innerHTML = '<button class="btn solid" data-self="1">我答出来了</button><button class="btn" data-self="0">没答全 / 再练</button><span class="sp"></span><a class="btn ghost" href="#/ch/' + q.c + '">本章速记</a>';
  if (gaveUp) finish(q, false, []);
}
function submit(q, picked) {
  var ok = false;
  if (picked[0] !== -1) {
    if (q.t === "multi") ok = sameSet(picked, q.a);
    else if (q.t === "single" || q.t === "tf") ok = picked[0] === q.a;
    else if (q.t === "fill") ok = q.a.every(function (answers, i) { return answers.some(function (a) { return norm(a) === norm(picked[i]); }); });
    else if (q.t === "order") ok = picked.every(function (v, i) { return v === i; }) && picked.length === q.items.length;
    else if (q.t === "match") ok = picked.every(function (v, i) { return v === i; });
  }
  finish(q, ok, picked);
}
function finish(q, ok, picked) {
  var r = rec(q.i); r.ts = Date.now(); if (ok) { r.c++; r.box = Math.min(3, r.box + 1); } else { r.w++; r.box = 0; } save();
  S.ans.push({ id: q.i, ok: ok, picked: picked });
  if (!ok) { if (!S.rq) S.rq = {}; if (!S.rq[q.i]) { S.rq[q.i] = 1; S.ids.push(q.i); } }
  saveSess();
  if (["single", "multi", "tf"].indexOf(q.t) >= 0) {
    var ansArr = Array.isArray(q.a) ? q.a : [q.a];
    qsa("#opts .opt").forEach(function (el) { var i = +el.getAttribute("data-i"); el.classList.remove("pick"); if (ansArr.indexOf(i) >= 0) el.classList.add("right"); else if (picked.indexOf(i) >= 0) el.classList.add("wrong"); el.disabled = true; });
  } else qsa("input,select,textarea,#seqpool button").forEach(function (el) { el.disabled = true; });
  qs("#qacts").innerHTML = '<button class="btn solid" id="next">' + (S.pos + 1 >= S.ids.length ? "看结果" : "下一题 →") + '</button><span class="sp"></span><a class="btn ghost" href="#/ch/' + q.c + '">本章速记</a>';
  qs("#next").addEventListener("click", next);
  var h = '<div class="verdict"><b>' + (ok ? "✓ 正确" : "✗ 还需巩固") + '</b><span>' + (q.t === "recall" ? "自评记录" : "正确答案") + "</span></div>";
  if (q.t !== "recall") h += '<div class="answerline">' + fmt(answerText(q, true)) + "</div>";
  else h += '<div class="model"><em>参考答案</em>' + fmt(q.a) + "</div>";
  if (q.e) h += '<div class="exp"><em>解析 / 记忆钩子</em>' + fmt(remapLetters(q, q.e)) + "</div>";
  if (!ok) {
    h += '<p class="small requeue">这道题已安排到本轮末尾，再做一次。</p>';
    var sims = similar(q, 3);
    if (sims.length) { h += '<div class="sim"><h4>同考点 · 换个问法立刻巩固</h4>'; sims.forEach(function (s, k) { var rr = DB.rec[s.i], st = rr && rr.box >= 2 ? "已掌握" : rr && rr.c + rr.w > 0 ? "错过 " + rr.w + " 次" : "没做过"; h += '<button class="sq" data-add="' + s.i + '"><span class="n">' + (k + 1) + '</span><span><b class="sqtype">' + TN[s.t] + '</b>' + fmt(s.q) + '</span><i class="meta">' + st + "</i></button>"; }); h += '<div class="acts" style="margin-top:12px"><button class="btn" id="addall">把这 ' + sims.length + ' 道排到下一题</button><span class="small">插到队首，练完继续原进度</span></div></div>'; }
  }
  qs("#after").innerHTML = h;
  var addall = qs("#addall"); if (addall) addall.addEventListener("click", function () { var ids = sims.map(function (s) { return s.i; }), rest = S.ids.slice(S.pos + 1).filter(function (id) { return ids.indexOf(id) < 0; }); S.ids = S.ids.slice(0, S.pos + 1).concat(ids, rest); saveSess(); next(); });
}
function next() { S.pos++; saveSess(); if (S.pos >= S.ids.length) return drawResult(); drawQ(); }
function drawResult() {
  var right = S.ans.filter(function (a) { return a.ok; }).length, total = S.ans.length;
  var h = '<section class="page"><div class="kicker">本轮结束</div><h1>' + esc(S.title) + '</h1><div class="score"><b>' + right + "/" + total + '</b><span>正确率 ' + pct(right, total) + '%</span></div><p class="lede">' + (right === total ? "全对。可以换「记忆强化」脱离选项再测一次。" : "错题已收入错题本；同考点不同题型可以继续追练。") + "</p>";
  if (right < total) { h += '<h2>本轮错的</h2><div class="wlist">'; S.ans.filter(function (a) { return !a.ok; }).forEach(function (a) { var q = QID[a.id]; h += '<div class="witem"><div class="q"><span class="minitype">' + TN[q.t] + '</span>' + fmt(q.q) + '</div><div class="a">' + fmt(answerText(q, true)) + "</div></div>"; }); h += "</div>"; }
  var first = QID[S.ids[0]], ch = first ? first.c : 1;
  h += '<div class="acts"><a class="btn solid" href="#/drill/' + ch + '?m=all&amp;o=shuffle&amp;t=' + Date.now() + '">再刷一遍</a><a class="btn" href="#/wrong">去错题本</a><a class="btn ghost" href="#/">回章节</a></div></section>'; app.innerHTML = h;
}

function renderWrong() {
  tab("wrong"); var list = QB.filter(function (q) { var r = DB.rec[q.i]; return r && r.w > 0 && r.box < 2; });
  var h = '<section class="page"><div class="kicker">错题本</div><h1>同一个考点，换种问法再答。</h1><p class="lede">连续答对 2 次才从这里消失。每题都能带出题干相近、考点相同、题型不同的 5 道题。</p>';
  if (!list.length) { h += '<div class="empty">还没有错题。去刷几章。</div><div class="acts"><a class="btn" href="#/">去章节</a></div></section>'; app.innerHTML = h; return; }
  h += '<div class="acts" style="margin-top:0"><button class="btn solid" id="allwrong">全部重练（' + list.length + '）</button><span class="small">乱序 · 错了会再出现</span></div>';
  var byCh = {}; list.forEach(function (q) { (byCh[q.c] = byCh[q.c] || []).push(q); });
  Object.keys(byCh).sort(function (a, b) { return a - b; }).forEach(function (k) { var c = CHMAP[+k]; h += "<h2>" + (c ? cLabel(+k) + " · " + esc(c.t) : cLabel(+k)) + '</h2><div class="wlist">'; byCh[k].forEach(function (q) { h += '<div class="witem"><div class="q"><span class="minitype">' + TN[q.t] + '</span>' + fmt(q.q) + '</div><div class="a">' + fmt(answerText(q, true)) + '</div><div style="margin-top:9px"><button class="btn ghost sm" data-sim="' + q.i + '">重练这道 + 同类 5 题</button></div></div>'; }); h += "</div>"; });
  h += "</section>"; app.innerHTML = h;
  qs("#allwrong").addEventListener("click", function () { startCustom(shuffle(list.map(function (q) { return q.i; })), "错题重练", "#/drill/wrong?m=wrong&t=" + Date.now()); });
}
function renderStats() {
  tab("stats"); var h = '<section class="page"><div class="kicker">统计</div><h1>题量有主次，弱项有去向。</h1><h2>各章</h2><div class="list">';
  CH.forEach(function (c) { var st = chStat(c.n); h += '<a class="row" href="#/ch/' + c.n + '"><span class="idx">' + (c.n < 10 ? "0" : "") + c.n + '</span><span class="tt"><b>' + esc(c.t) + '</b><em>' + weightName(c) + " · " + st.total + " 题 · 错题 " + st.wrong + '</em></span><span class="pg">' + pct(st.mastered, st.total) + '%</span><span class="bar"><i style="width:' + pct(st.mastered, st.total) + '%"></i></span></a>'; }); h += "</div>";
  var kp = {}; QB.forEach(function (q) { var r = DB.rec[q.i]; if (!r || r.c + r.w === 0) return; var k = q.c + "|" + q.k; if (!kp[k]) kp[k] = { c: q.c, k: q.k, c0: 0, w0: 0 }; kp[k].c0 += r.c; kp[k].w0 += r.w; });
  var arr = Object.keys(kp).map(function (k) { return kp[k]; }).filter(function (x) { return x.c0 + x.w0 >= 3; }).sort(function (a, b) { return a.c0 / (a.c0 + a.w0) - b.c0 / (b.c0 + b.w0); });
  h += "<h2>最该补的考点</h2>"; if (!arr.length) h += '<p class="small">做过 3 题以上才会有排序。</p>'; else { h += '<div class="list">'; arr.slice(0, 8).forEach(function (x) { var name = x.k; (CHMAP[x.c].kps || []).forEach(function (p) { if (p[0] === x.k) name = p[1]; }); h += '<a class="row" href="#/drill/' + x.c + '?m=all&amp;o=shuffle"><span class="idx">' + pct(x.c0, x.c0 + x.w0) + '%</span><span class="tt"><b>' + esc(name) + '</b><em>第 ' + x.c + ' 章</em></span><span class="pg">' + x.c0 + "/" + (x.c0 + x.w0) + "</span></a>"; }); h += "</div>"; }
  h += '<h2>数据</h2><p class="small">两科使用独立的本机存储。旧版习概记录已自动迁移；换浏览器或清缓存会清零。</p><div class="acts"><button class="btn ghost" id="reset">清空本科进度</button></div></section>'; app.innerHTML = h;
  qs("#reset").addEventListener("click", function () { if (!confirm("清空本科所有做题记录？不可恢复。")) return; DB = { rec: {} }; save(); try { sessionStorage.removeItem(SS); } catch (e) {} renderStats(); });
}

app.addEventListener("click", function (e) {
  var opt = e.target.closest && e.target.closest(".opt");
  if (opt && !opt.disabled && S) { var q = QID[S.ids[S.pos]], i = +opt.getAttribute("data-i"); if (q.t === "multi") { opt.classList.toggle("pick"); var ix = curPick.indexOf(i); if (ix >= 0) curPick.splice(ix, 1); else curPick.push(i); } else submit(q, [i]); return; }
  var seq = e.target.closest && e.target.closest("[data-seq]");
  if (seq && !seq.disabled && S) { var q2 = QID[S.ids[S.pos]], idx = +seq.getAttribute("data-seq"); if (curOrder.indexOf(idx) < 0) { curOrder.push(idx); seq.disabled = true; drawSeq(q2); } return; }
  var self = e.target.closest && e.target.closest("[data-self]");
  if (self && S) { var qr = QID[S.ids[S.pos]], good = self.getAttribute("data-self") === "1", userText = qs("#recalltext") ? qs("#recalltext").value : ""; finish(qr, good, [userText]); return; }
  var sim = e.target.closest && e.target.closest("[data-sim]");
  if (sim) { var qq = QID[sim.getAttribute("data-sim")], ids = similar(qq, 5).map(function (s) { return s.i; }); startCustom([qq.i].concat(ids), "相似题 · " + (CHMAP[qq.c] ? CHMAP[qq.c].t : ""), "#/drill/" + qq.c + "?m=all&o=seq&t=" + Date.now()); return; }
  var addOne = e.target.closest && e.target.closest("[data-add]");
  if (addOne && S) { var id = addOne.getAttribute("data-add"), rest = S.ids.slice(S.pos + 1).filter(function (x) { return x !== id; }); S.ids = S.ids.slice(0, S.pos + 1).concat([id], rest); saveSess(); next(); }
});
document.addEventListener("keydown", function (e) {
  if (!S || /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) { if (e.key === "Enter" && document.activeElement.classList.contains("blank")) { var g = qs("#go"); if (g) g.click(); } return; }
  if (e.key >= "1" && e.key <= "6") { var els = qsa("#opts .opt"), el = els[+e.key - 1]; if (el && !el.disabled) el.click(); }
  else if (e.key === "Enter") { var n = qs("#next") || qs("#go"); if (n && !n.disabled) n.click(); }
});
window.addEventListener("hashchange", function () { if (!parseHash().parts.length) S = null; render(); });
document.title = SITE.name + " · 刷题";
var brand = qs(".brand"); if (brand) brand.innerHTML = esc(SITE.short || SITE.name) + "<span>刷题</span>";
var foot = qs("#footcount"); if (foot) foot.textContent = SITE.name + " · " + QB.length + " 题 · 7 类题型";
render();
})();
