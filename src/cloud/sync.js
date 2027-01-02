/* 极简云端进度同步（自建账号：POST /api/auth/register|login，GET/PUT /api/cloud）
   整包 LWW：以 updated 毫秒时间戳判定新旧；未配置 window.BFU_CLOUD.api 时直接返回，不影响离线使用。 */
(function () {
  'use strict';
  var cfg = window.BFU_CLOUD;
  if (!cfg || !cfg.api) return;

  var BASE = String(cfg.api).replace(/\/+$/, '');
  var SESS_KEY = 'bfu.cloud.session';
  var UPD_KEY = 'bfu.cloud.updated';
  var BACKUP_KEY = 'bfu.cloud.localBackup';
  var KEYS = [
    'xigai.v2', 'maogai.v2', 'xigai.rush.v1', 'maogai.rush.v1',
    'bfu_stem_quiz_v1', 'bfu_ebbinghaus_v1'
  ];
  var applying = false, timer = null, msg = null;
  var render = function () {};

  if (sessionStorage.getItem('bfu.cloud.reloaded')) {
    sessionStorage.removeItem('bfu.cloud.reloaded');
  }

  var rawSet = Storage.prototype.setItem;
  function rawGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function rawPut(k, v) { try { rawSet.call(localStorage, k, String(v)); } catch (e) {} }

  function readSession() {
    try {
      var s = JSON.parse(rawGet(SESS_KEY) || 'null');
      return s && s.token && s.name ? s : null;
    } catch (e) { return null; }
  }
  var session = readSession();

  function getUpd() {
    var v = parseInt(rawGet(UPD_KEY) || '0', 10);
    return isNaN(v) ? 0 : v;
  }
  function setUpd(v) { rawPut(UPD_KEY, v || 0); }

  function esc(s) {
    return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function api(path, method, body, token) {
    var h = { 'Content-Type': 'application/json' };
    if (token) h['Authorization'] = 'Bearer ' + token;
    return fetch(BASE + path, {
      method: method || 'GET', headers: h,
      body: body ? JSON.stringify(body) : undefined
    }).then(function (r) {
      return r.text().then(function (t) {
        var j = null;
        try { j = t ? JSON.parse(t) : null; } catch (e) {}
        if (!r.ok) {
          var err = new Error((j && (j.error || j.message)) || ('HTTP ' + r.status));
          err.status = r.status;
          throw err;
        }
        return j;
      });
    });
  }

  function collect() {
    var d = {};
    for (var i = 0; i < KEYS.length; i++) {
      var v = rawGet(KEYS[i]);
      if (v !== null) d[KEYS[i]] = v;
    }
    return d;
  }
  function apply(d) {
    if (!d || typeof d !== 'object') return;
    for (var i = 0; i < KEYS.length; i++) {
      var k = KEYS[i];
      if (Object.prototype.hasOwnProperty.call(d, k) && d[k] !== null && d[k] !== undefined) {
        rawPut(k, String(d[k]));
      }
    }
  }
  function hasLocalData() {
    var d = collect();
    for (var k in d) { if (Object.prototype.hasOwnProperty.call(d, k)) return true; }
    return false;
  }

  Storage.prototype.setItem = function (k, v) {
    rawSet.call(this, k, v);
    if (this === localStorage && !applying && KEYS.indexOf(k) >= 0 && session) {
      rawPut(UPD_KEY, Date.now());
      schedulePush();
    }
  };

  function push(sess) {
    sess = sess || session;
    if (!sess) return Promise.resolve();
    var upd = getUpd() || Date.now();
    if (!getUpd()) setUpd(upd);
    return api('/api/cloud', 'PUT', { data: collect(), updated: upd }, sess.token).then(function (r) {
      if (r && r.stored === false) {
        try { sessionStorage.setItem(BACKUP_KEY, JSON.stringify(collect())); } catch (e) {}
        applying = true;
        apply(r.data || {});
        applying = false;
        setUpd(r.updated || 0);
        setStatus('云端有更新版本，已载入云端进度');
        if (!sessionStorage.getItem('bfu.cloud.reloaded')) {
          sessionStorage.setItem('bfu.cloud.reloaded', '1');
          location.reload();
        }
      } else if (r && r.updated) {
        setUpd(r.updated);
      }
      return r;
    });
  }
  function schedulePush() {
    if (timer) clearTimeout(timer);
    timer = setTimeout(function () {
      timer = null;
      push().catch(function (e) { if (e.status === 401) expire(); else setStatus('同步失败：' + e.message, true); });
    }, 1200);
  }
  function setStatus(text, isErr) {
    if (!msg) return;
    msg.textContent = text || '';
    msg.className = 'msg' + (isErr ? ' err' : '');
  }
  function expire() {
    session = null;
    try { localStorage.removeItem(SESS_KEY); } catch (e) {}
    setStatus('登录已过期，请重新登录', true);
    render();
  }

  function pull(sess) {
    sess = sess || session;
    if (!sess) return Promise.resolve();
    return api('/api/cloud', 'GET', null, sess.token).then(function (r) {
      var remote = r && r.data, ru = (r && r.updated) || 0;
      var local = collect(), hasLocal = hasLocalData();
      if (!remote || !ru) {
        if (hasLocal) {
          if (!getUpd()) setUpd(Date.now());
          return push(sess).then(function () { setStatus('已同步本机进度到云端'); });
        }
        setStatus('已同步');
        return;
      }
      if (ru > getUpd()) {
        var same = JSON.stringify(local) === JSON.stringify(remote);
        if (!same) {
          try { sessionStorage.setItem(BACKUP_KEY, JSON.stringify(local)); } catch (e) {}
          applying = true;
          apply(remote);
          applying = false;
          setUpd(ru);
          setStatus('已载入云端进度');
          if (!sessionStorage.getItem('bfu.cloud.reloaded')) {
            sessionStorage.setItem('bfu.cloud.reloaded', '1');
            location.reload();
          }
          return;
        }
        setUpd(ru);
      } else if (hasLocal && getUpd() > ru) {
        return push(sess).then(function () { setStatus('已同步到云端'); });
      }
      setStatus('已同步');
    }).catch(function (e) {
      if (e.status === 401) expire();
      else setStatus('云端连接失败，进度仍保存在本机', true);
    });
  }

  /* ---------- 极简黑白 UI ---------- */
  function initUI() {
    var style = document.createElement('style');
    style.textContent = [
      '#bfu-cloud-btn{position:fixed;right:14px;bottom:14px;z-index:9998;border:1px solid #111;',
      'background:#fff;color:#111;padding:8px 12px;font:12px/1.4 ui-monospace,Menlo,Consolas,monospace;',
      'cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.12);min-height:36px;max-width:calc(100vw - 28px)}',
      '#bfu-cloud-btn:hover{background:#111;color:#fff}',
      '#bfu-cloud-panel{position:fixed;right:14px;bottom:60px;z-index:9999;width:min(330px,calc(100vw - 28px));',
      'border:1px solid #111;background:#fff;color:#111;padding:16px;box-shadow:0 6px 24px rgba(0,0,0,.18);',
      'font:13px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;display:none}',
      '#bfu-cloud-panel.open{display:block}',
      '#bfu-cloud-panel h4{margin:0 0 6px;font-size:15px;font-weight:600;letter-spacing:.02em}',
      '#bfu-cloud-panel p{margin:0 0 10px;font-size:12px;color:#6b6b6b}',
      '#bfu-cloud-panel input{width:100%;box-sizing:border-box;border:1px solid #bdbdbd;padding:8px 9px;',
      'font:13px inherit;margin-bottom:8px;min-height:36px;background:#fff;color:#111}',
      '#bfu-cloud-panel .row{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px}',
      '#bfu-cloud-panel button.b{display:inline-block;border:1px solid #111;background:#fff;color:#111;',
      'padding:7px 11px;font:12px inherit;cursor:pointer;min-height:34px}',
      '#bfu-cloud-panel button.b:hover{background:#111;color:#fff}',
      '#bfu-cloud-panel button.b.solid{background:#111;color:#fff}',
      '#bfu-cloud-panel button.b:disabled{opacity:.4;cursor:default}',
      '#bfu-cloud-panel .msg{font-size:12px;color:#6b6b6b;min-height:18px;margin:4px 0 8px;word-break:break-word}',
      '#bfu-cloud-panel .msg.err{color:#b00020}',
      '#bfu-cloud-panel .hd{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}',
      '#bfu-cloud-panel .x{border:0;background:none;cursor:pointer;font:16px/1 monospace;padding:4px 6px}',
      '@media(max-width:400px){#bfu-cloud-btn{right:10px;bottom:10px;padding:8px 10px}#bfu-cloud-panel{right:10px;bottom:56px}}'
    ].join('');
    document.head.appendChild(style);

    var btn = document.createElement('button');
    btn.id = 'bfu-cloud-btn';
    btn.type = 'button';
    var panel = document.createElement('div');
    panel.id = 'bfu-cloud-panel';
    panel.innerHTML = '<div class="hd"><h4>学习进度云同步</h4><button type="button" class="x" aria-label="关闭">×</button></div>' +
      '<p>登录后自动同步六科刷题、记忆卡与冲刺进度；数据仅本人可见。与数据结构课设练习站同一账号。</p>' +
      '<div class="msg" id="bfu-cloud-msg"></div>' +
      '<div id="bfu-cloud-body"></div>';
    document.body.appendChild(btn);
    document.body.appendChild(panel);
    var body = panel.querySelector('#bfu-cloud-body');
    msg = panel.querySelector('#bfu-cloud-msg');

    function doAuth(mode) {
      var user = body.querySelector('#bfu-c-user').value.trim();
      var pass = body.querySelector('#bfu-c-pass').value;
      if (user.length < 2) { setStatus('用户名至少 2 位', true); return; }
      if (pass.length < 6) { setStatus('密码至少 6 位', true); return; }
      setStatus(mode === 'reg' ? '注册中…' : '登录中…');
      api(mode === 'reg' ? '/api/auth/register' : '/api/auth/login', 'POST',
        { name: user, password: pass })
        .then(function (r) {
          session = { token: r.token, name: r.name, uid: r.uid };
          rawPut(SESS_KEY, JSON.stringify(session));
          render();
          setStatus('登录成功，正在同步…');
          return pull(session);
        }).catch(function (e) {
          setStatus((mode === 'reg' ? '注册失败：' : '登录失败：') + e.message, true);
        });
    }

    render = function () {
      if (!session) {
        btn.textContent = '云同步 · 登录';
        body.innerHTML = '<input id="bfu-c-user" type="text" placeholder="用户名（2-20 位）" autocomplete="username">' +
          '<input id="bfu-c-pass" type="password" placeholder="密码（至少 6 位）" autocomplete="current-password">' +
          '<div class="row"><button type="button" class="b solid" id="bfu-c-login">登录并同步</button>' +
          '<button type="button" class="b" id="bfu-c-reg">注册新账号</button></div>';
        body.querySelector('#bfu-c-login').onclick = function () { doAuth('login'); };
        body.querySelector('#bfu-c-reg').onclick = function () { doAuth('reg'); };
        body.querySelector('#bfu-c-pass').onkeydown = function (e) {
          if (e.key === 'Enter' || e.keyCode === 13) doAuth('login');
        };
      } else {
        btn.textContent = '✓ 已同步 · ' + (session.name || '账号');
        var backup = false;
        try { backup = !!sessionStorage.getItem(BACKUP_KEY); } catch (e) {}
        body.innerHTML = '<p style="margin-bottom:10px">账号：<b>' + esc(session.name) + '</b></p>' +
          '<div class="row">' +
          '<button type="button" class="b solid" id="bfu-c-now">立即同步</button>' +
          (backup ? '<button type="button" class="b" id="bfu-c-restore">用本机覆盖云端</button>' : '') +
          '<button type="button" class="b" id="bfu-c-out">退出登录</button></div>';
        body.querySelector('#bfu-c-now').onclick = function () {
          setStatus('同步中…');
          pull().then(function () {})
            .catch(function (e) { if (e.status === 401) expire(); else setStatus('同步失败：' + e.message, true); });
        };
        if (backup) body.querySelector('#bfu-c-restore').onclick = function () {
          try {
            applying = true;
            apply(JSON.parse(sessionStorage.getItem(BACKUP_KEY) || '{}'));
            applying = false;
            sessionStorage.removeItem(BACKUP_KEY);
          } catch (e) { applying = false; }
          setUpd(Date.now());
          setStatus('正在上传本机进度…');
          push().then(function () { setStatus('已用本机进度覆盖云端'); location.reload(); })
            .catch(function (e) { setStatus('上传失败：' + e.message, true); });
        };
        body.querySelector('#bfu-c-out').onclick = function () {
          var t = session && session.token;
          if (t) { fetch(BASE + '/api/auth/logout', { method: 'POST', headers: { 'Authorization': 'Bearer ' + t } }).catch(function () {}); }
          session = null;
          try { localStorage.removeItem(SESS_KEY); } catch (e) {}
          setStatus('已退出，进度仍保存在本机');
          render();
        };
      }
    };

    btn.onclick = function () { panel.classList.toggle('open'); };
    panel.querySelector('.x').onclick = function () { panel.classList.remove('open'); };
    document.addEventListener('click', function (e) {
      if (panel.classList.contains('open') && !panel.contains(e.target) && e.target !== btn) {
        panel.classList.remove('open');
      }
    });
    window.addEventListener('storage', function (e) {
      if (KEYS.indexOf(e.key) >= 0 && session) schedulePush();
    });
    document.addEventListener('visibilitychange', function () {
      if (!document.hidden && session && timer) {
        clearTimeout(timer); timer = null;
        push().catch(function () {});
      }
    });
  }

  function boot() {
    initUI();
    render();
    if (session) {
      setStatus('正在校验登录状态…');
      api('/api/auth/me', 'GET', null, session.token)
        .then(function (j) {
          if (j && j.name) session.name = j.name;
          return pull(session);
        })
        .catch(function (e) {
          if (e.status === 401) expire();
          else setStatus('云端连接失败，进度仍保存在本机', true);
        });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
