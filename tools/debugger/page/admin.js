// The Dev Admin's page (35.18c - files/spec/171-DevAdmin.md section 4). Every value comes from the backend (/api,
// server.py) with the token; every text from it is escaped before it is shown (a log line is never HTML).
(function () {
  'use strict';

  // The token: given once in the part after # (a browser never sends it), then kept for this tab only
  var token = (location.hash.match(/token=([\w-]+)/) || [])[1] || sessionStorage.getItem('fusion-admin-token') || '';
  if (token) { sessionStorage.setItem('fusion-admin-token', token); }
  var firstPage = /page=specs/.test(location.hash) ? 'specs' : 'runs';
  var hashZoom = parseFloat((location.hash.match(/zoom=([\d.]+)/) || [])[1]);
  if (location.hash) { history.replaceState(null, '', location.pathname); }

  var $ = function (id) { return document.getElementById(id); };
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function bytes(n) {
    if (n == null || isNaN(n)) { return '-'; }
    var units = ['B', 'KB', 'MB', 'GB', 'TB'], i = 0;
    while (n >= 1024 && i < units.length - 1) { n /= 1024; i++; }
    return (i ? n.toFixed(n < 10 ? 1 : 0) : n) + ' ' + units[i];
  }
  function clock(t) { return t ? new Date(t * 1000).toLocaleTimeString() : '-'; }
  function span(s) { s = Math.round(s || 0); return Math.floor(s / 60) + 'm ' + ('0' + s % 60).slice(-2) + 's'; }
  function banner(text) { $('banner').textContent = text || ''; $('banner').classList.toggle('hidden', !text); }

  function api(path, body) {
    var options = { headers: { 'X-Admin-Token': token } };
    if (body !== undefined) {
      options.method = 'POST';
      options.headers['Content-Type'] = 'application/json';
      options.body = JSON.stringify(body);
    }
    return fetch(path, options).then(function (r) {
      return r.json().then(function (data) {
        if (r.status === 401) { banner('No token, or the wrong one - open the Dev Admin from its window (python tools/debugger/admin.py).'); }
        if (!r.ok) { throw new Error(data.error || r.statusText); }
        return data;
      });
    });
  }

  // ---------------------------------------------------------------- the layout, changed to suit and remembered
  // (user, 2026-12-29): zoom, the side buttons, the failed tests, folded sections, the log area's height
  var layout = {};
  try { layout = JSON.parse(localStorage.getItem('fusion-admin-layout') || '{}') || {}; } catch (e) { layout = {}; }
  layout.folded = layout.folded || {};
  function saveLayout() { try { localStorage.setItem('fusion-admin-layout', JSON.stringify(layout)); } catch (e) { /* private window */ } }
  function zoom() { return layout.z || 1; }
  function setZoom(z) {
    layout.z = Math.round(Math.max(0.5, Math.min(2.5, z)) * 10) / 10;
    document.documentElement.style.setProperty('--z', layout.z);
    $('zoom-reset').textContent = Math.round(layout.z * 100) + '%';
    saveLayout();
  }
  $('zoom-in').addEventListener('click', function () { setZoom(zoom() + 0.1); });
  $('zoom-out').addEventListener('click', function () { setZoom(zoom() - 0.1); });
  $('zoom-reset').addEventListener('click', function () { setZoom(1); });
  window.addEventListener('wheel', function (e) {
    if (e.ctrlKey) { e.preventDefault(); setZoom(zoom() + (e.deltaY < 0 ? 0.1 : -0.1)); }
  }, { passive: false });
  window.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && document.body.classList.contains('logmax')) { setLogMax(false); }
    if (!e.ctrlKey) { return; }
    if (e.key === '=' || e.key === '+') { e.preventDefault(); setZoom(zoom() + 0.1); }
    if (e.key === '-') { e.preventDefault(); setZoom(zoom() - 0.1); }
    if (e.key === '0') { e.preventDefault(); setZoom(1); }
  });
  function setFlag(flag, cls, button, on, offText, onText) {
    layout[flag] = on;
    document.body.classList.toggle(cls, on);
    if (button) { $(button).textContent = on ? onText : offText; }
    saveLayout();
  }
  $('side-toggle').addEventListener('click', function () { setFlag('noside', 'noside', 'side-toggle', !layout.noside, 'Hide buttons', 'Show buttons'); });
  $('failed-toggle').addEventListener('click', function () { setFlag('nofailed', 'nofailed', 'failed-toggle', !layout.nofailed, 'Hide failed tests', 'Show failed tests'); });
  function setLogMax(on) {
    document.body.classList.toggle('logmax', on);
    $('log-max').textContent = on ? 'Back (Esc)' : 'Full screen log';
    if (on) { $('sec-logs').classList.remove('folded'); }
  }
  $('log-max').addEventListener('click', function () { setLogMax(!document.body.classList.contains('logmax')); });
  document.querySelectorAll('.fold-box').forEach(function (box) {
    var button = box.querySelector('.head .fold');
    function show() { button.textContent = box.classList.contains('folded') ? '+' : '-'; }
    if (layout.folded[box.id]) { box.classList.add('folded'); }
    show();
    button.addEventListener('click', function () {
      box.classList.toggle('folded');
      layout.folded[box.id] = box.classList.contains('folded');
      show(); saveLayout();
    });
  });
  if (layout.logH) { $('logarea').style.height = layout.logH + 'px'; }
  if (window.ResizeObserver) {
    new ResizeObserver(function () {
      if (document.body.classList.contains('logmax') || $('sec-logs').classList.contains('folded')) { return; }
      var h = $('logarea').offsetHeight;
      if (h > 0) { layout.logH = h; saveLayout(); }
    }).observe($('logarea'));
  }
  setZoom(hashZoom || zoom());
  setFlag('noside', 'noside', 'side-toggle', !!layout.noside, 'Hide buttons', 'Show buttons');
  setFlag('nofailed', 'nofailed', 'failed-toggle', !!layout.nofailed, 'Hide failed tests', 'Show failed tests');

  var state = { paused: false, every: 2, tab: 'log:check', runNext: 0, runLines: [], picked: {}, records: [],
                failed: [], whyOf: {}, commands: [], runs: [], docker: null, wsl: null, status: {},
                busiest: {}, busiestAt: 0, slowAt: 0, trail: null, machine: null, page: 'runs' };

  // ---------------------------------------------------------------- the two pages
  document.querySelectorAll('.page-tab').forEach(function (tab) {
    tab.addEventListener('click', function () {
      document.querySelectorAll('.page-tab').forEach(function (t) { t.classList.remove('on'); });
      tab.classList.add('on');
      state.page = tab.dataset.page;
      $('page-runs').classList.toggle('hidden', state.page !== 'runs');
      $('page-specs').classList.toggle('hidden', state.page !== 'specs');
      refresh(true);
    });
  });

  // ---------------------------------------------------------------- the commands, as buttons
  function running(name) { return state.runs.some(function (r) { return r.name === name && r.state === 'running'; }); }
  function groupReady(group, name) {
    if (group === 'docker') { return state.docker && state.docker.running; }
    if (group === 'wsl') {
      if (!state.wsl || !state.wsl.installed) { return false; }
      return name === 'wsl-setup' || state.wsl.distros.some(function (d) { return !d.docker; });
    }
    return true;
  }
  function start(name, options) {
    api('/api/commands/' + name, options ? { options: options } : {}).then(function (run) {
      state.tab = 'run:' + run.id; state.runNext = 0; state.runLines = [];
      refresh(true);
    }).catch(function (e) { banner(e.message); });
  }
  function drawButtons() {
    ['pc', 'docker', 'wsl'].forEach(function (group) {
      var box = $('group-' + group), html = '';
      state.commands.forEach(function (c, i) {
        if (c.group !== group || c.options.length) { return; }
        var first = (group === 'pc' && c.name === 'check') || (group !== 'pc' && /^(docker|wsl)$/.test(c.name));
        var off = !groupReady(group, c.name) || running(c.name);
        html += '<button data-command="' + esc(c.name) + '"' + (first ? ' class="primary wide"' : '') +
                (off ? ' disabled' : '') + '>' + esc(c.label) + '</button>';
      });
      if (group === 'pc') {
        html += '<button class="wide" data-command="example"' + (running('example') ? ' disabled' : '') + '>Run the example</button>';
      }
      box.innerHTML = html;
    });
    var hasWsl = state.commands.some(function (c) { return c.group === 'wsl'; });
    $('wsl-head').classList.toggle('hidden', !hasWsl);
    $('wsl-note').textContent = hasWsl && state.wsl ? state.wsl.note : '';
    $('retest-pc').disabled = !pickedTests().length || running('retest');
    $('retest-docker').disabled = !pickedTests().length || running('docker-retest') || !groupReady('docker');
  }
  document.querySelector('.side').addEventListener('click', function (e) {
    var b = e.target.closest('button[data-command]');
    if (!b || b.disabled) { return; }
    if (b.dataset.command === 'example') { start('example', { example: $('example').value }); }
    else { start(b.dataset.command); }
  });

  function drawSystems() {
    var d = state.docker || {}, w = state.wsl || {}, m = state.machine || {}, t = m.tools || {};
    function row(dot, name, text) {
      return '<div><span><span class="dot ' + dot + '"></span>' + esc(name) + '</span><span>' + esc(text) + '</span></div>';
    }
    var html = row(d.running ? 'ok' : (d.installed ? 'run' : ''), 'Docker', d.running ? 'running' : (d.note || '...'));
    if (d.image) { html += '<div><span class="dim">&nbsp;&nbsp;&nbsp;image fusion-linux</span><span class="dim">' + esc(d.image) + '</span></div>'; }
    if (state.commands.some(function (c) { return c.group === 'wsl'; })) {
      var own = (w.distros || []).filter(function (x) { return !x.docker; });
      html += row(own.length ? 'ok' : (w.installed ? 'run' : ''), 'WSL', own.length ? own.map(function (x) { return x.name + ' ' + x.state; }).join(', ') : (w.installed ? 'no distro of its own' : 'not installed'));
    }
    html += row(t.gcc && t.gcc !== 'not found' ? 'ok' : 'fail', 'GCC', t.gcc || '...');
    html += row('ok', 'Python', t.python || '...');
    html += row(state.status.psutil ? 'ok' : 'run', 'psutil', state.status.psutil ? 'installed' : 'not installed - no CPU / memory');
    $('systems').innerHTML = html;
  }

  // ---------------------------------------------------------------- what is running
  function drawRunning() {
    var html = '<tr><th>Run</th><th>Where</th><th>Started</th><th>Time</th><th>Stage</th><th>State</th><th></th></tr>';
    var stage = state.status.stage || {};
    state.runs.forEach(function (r) {
      var cls = { running: 'run', passed: 'ok', failed: 'fail', stopped: 'dim' }[r.state];
      var text = { running: 'running', passed: '[OK] finished', failed: '[FAIL] exit ' + r.returncode, stopped: 'stopped' }[r.state];
      var st = r.state === 'running' && r.where === 'This PC' && stage.state === 'running' ? stage.text : '-';
      html += '<tr><td>' + esc(r.label) + '</td><td>' + esc(r.where) + '</td><td>' + clock(r.started) + '</td><td>' +
              span(r.seconds) + '</td><td>' + esc(st) + '</td><td class="' + cls + '">' + esc(text) + '</td><td>' +
              (r.state === 'running' ? '<button class="stop" data-stop="' + esc(r.id) + '">Stop</button> ' : '') +
              '<button data-log="' + esc(r.id) + '">Log</button></td></tr>';
    });
    ((state.docker || {}).containers || []).forEach(function (c) {
      if (!/^fusion-linux-\d+$/.test(c.name)) { return; }
      html += '<tr><td>' + esc(c.name) + '</td><td>Docker</td><td>' + esc(c.started) + '</td><td></td><td></td><td class="run">' +
              esc(c.cpu + ' ' + c.memory) + '</td><td></td></tr>';
      (state.busiest[c.name] || []).forEach(function (line) { html += '<tr class="busy"><td colspan="7">' + esc(line) + '</td></tr>'; });
    });
    $('running').innerHTML = html;
    var linux = state.status.linux;
    $('running-note').textContent = !state.runs.length ? 'Nothing started from here yet - every command is a button on the left.' :
      (linux ? 'Linux run in progress: ' + linux + ' - its Stop is the runner\'s own (never the container).' : '');
  }
  $('running').addEventListener('click', function (e) {
    var stop = e.target.closest('button[data-stop]'), log = e.target.closest('button[data-log]');
    if (stop) {
      stop.disabled = true;
      api('/api/runs/' + stop.dataset.stop + '/stop', {}).then(function (r) { banner(''); $('running-note').textContent = r.message; })
        .catch(function (err) { banner(err.message); });
    }
    if (log) { selectTab('run:' + log.dataset.log); }
  });

  // ---------------------------------------------------------------- the logs
  var FILE_LOGS = ['check', 'compile', 'linux', 'example'];
  function selectTab(key) { state.tab = key; state.runNext = 0; state.runLines = []; state.whyOf = {}; drawn = ''; $('follow').checked = true; refreshLog(); drawTabs(); }
  function drawTabs() {
    var tabs = state.runs.slice(0, 6).map(function (r) { return ['run:' + r.id, r.label + ' (' + r.where + ')']; })
      .concat(FILE_LOGS.map(function (n) { return ['log:' + n, n]; }));
    var open = state.failuresOpen == null ? '' : ' (' + state.failuresOpen + ' open)';
    tabs.push(['failures', 'failures' + open]);
    if (/^record:/.test(state.tab)) { tabs.push([state.tab, 'kept ' + state.tab.slice(7)]); }
    $('logtabs').innerHTML = tabs.map(function (t) {
      return '<div class="tab' + (t[0] === state.tab ? ' on' : '') + '" data-tab="' + esc(t[0]) + '">' + esc(t[1]) + '</div>';
    }).join('');
  }
  $('logtabs').addEventListener('click', function (e) { var t = e.target.closest('.tab'); if (t) { selectTab(t.dataset.tab); } });

  function colour(line, find) {
    var html = esc(line);
    if (find) {
      var at = html.toLowerCase().split(esc(find).toLowerCase());
      if (at.length > 1) {
        var out = '', pos = 0, n = esc(find).length;
        at.forEach(function (part, i) {
          out += html.substr(pos, part.length); pos += part.length;
          if (i < at.length - 1) { out += '<mark>' + html.substr(pos, n) + '</mark>'; pos += n; }
        });
        html = out;
      }
    }
    return html.replace(/\[OK\]/g, '<span class="ok">[OK]</span>').replace(/\[FAIL\]/g, '<span class="fail">[FAIL]</span>');
  }
  // The log is drawn again only when it changed, and keeps its place: scrolling up turns Follow off (so it never
  // jumps to the end while you read), scrolling back to the end turns it on again (user, 2026-12-29)
  var drawn = '', drawing = false;
  function showLines(lines, what) {
    var pre = $('log'), find = $('search').value.trim();
    var key = state.tab + '|' + find + '|' + lines.length + '|' + (lines[lines.length - 1] || '') + '|' + (lines[0] || '');
    $('logwhat').textContent = what || '';
    if (key !== drawn) {
      drawn = key;
      var top = pre.scrollTop;
      drawing = true;
      pre.innerHTML = lines.length ? lines.map(function (l) { return colour(l, find); }).join('\n') : '<span class="dim">(empty)</span>';
      pre.scrollTop = $('follow').checked ? pre.scrollHeight : top;
      drawing = false;
      failedFrom(lines);
    }
  }
  $('log').addEventListener('scroll', function () {
    if (drawing) { return; }
    var pre = $('log'), atEnd = pre.scrollTop + pre.clientHeight >= pre.scrollHeight - 24;
    $('follow').checked = atEnd;
  });
  $('follow').addEventListener('change', function () { if ($('follow').checked) { $('log').scrollTop = $('log').scrollHeight; } });
  $('top').addEventListener('click', function () { $('follow').checked = false; $('log').scrollTop = 0; });
  $('bottom').addEventListener('click', function () { $('follow').checked = true; $('log').scrollTop = $('log').scrollHeight; });
  var FAILED = /^(?:FAILED|ERROR) (tests\/[\w\/.-]+\.py::\S+)(?: - (.*))?$/;
  function failedFrom(lines) {
    var seen = {}, list = [];
    lines.forEach(function (l) {
      var m = FAILED.exec(l.trim());
      if (m && !seen[m[1]]) { seen[m[1]] = 1; list.push({ test: m[1], why: m[2] || '' }); }
    });
    if (!list.length && state.tab === 'log:check' && state.failed.length) { return drawFailed(state.failed); }
    drawFailed(list);
  }
  function drawFailed(list) {
    $('failed-head').textContent = 'Failed tests (' + list.length + ')';
    state.whyOf = {};
    $('failed-list').innerHTML = list.length ? list.map(function (f) {
      state.whyOf[f.test] = f.why;
      return '<div class="item" data-test="' + esc(f.test) + '"><input type="checkbox"' + (state.picked[f.test] ? ' checked' : '') +
             ' data-pick="' + esc(f.test) + '"><span>' + esc(f.test) + '</span></div>';
    }).join('') : '<div class="empty">none in this log</div>';
    drawButtons();
  }
  function pickedTests() { return Object.keys(state.picked).filter(function (k) { return state.picked[k]; }); }
  $('failed-list').addEventListener('click', function (e) {
    var pick = e.target.closest('input[data-pick]'), item = e.target.closest('.item');
    if (pick) { state.picked[pick.dataset.pick] = pick.checked; drawButtons(); return; }
    if (item) {
      document.querySelectorAll('#failed-list .item').forEach(function (i) { i.classList.remove('on'); });
      item.classList.add('on');
      $('failed-why').textContent = state.whyOf[item.dataset.test] || '(no reason on the summary line - search the log for its name)';
      $('search').value = item.dataset.test.split('::').pop();
      refreshLog();
    }
  });
  $('retest-pc').addEventListener('click', function () { start('retest', { tests: pickedTests() }); });
  $('retest-docker').addEventListener('click', function () { start('docker-retest', { tests: pickedTests() }); });
  $('find').addEventListener('click', function () {
    refreshLog();
    setTimeout(function () { var m = $('log').querySelector('mark'); if (m) { $('follow').checked = false; m.scrollIntoView({ block: 'center' }); } }, 300);
  });
  $('search').addEventListener('keydown', function (e) { if (e.key === 'Enter') { $('find').click(); } });

  function refreshLog() {
    var tab = state.tab;
    if (/^run:/.test(tab)) {
      var id = tab.slice(4);
      return api('/api/runs/' + id + '/log?from=' + state.runNext).then(function (r) {
        if (state.tab !== tab) { return; }
        state.runLines = state.runLines.concat(r.lines).slice(-5000);
        state.runNext = r.next;
        showLines(state.runLines, r.first ? r.first + ' older lines in the log file only' : '');
      }).catch(function () { selectTab('log:check'); });
    }
    if (/^record:/.test(tab)) {
      return api('/api/records/' + tab.slice(7)).then(function (r) {
        showLines(r.tail, r.label + ' (' + r.where + ') - ' + r.state + ', ' + span(r.seconds) + ', the last 400 lines');
      });
    }
    if (tab === 'failures') {
      return api('/api/failures').then(function (f) {
        state.failed = f.tests;
        showLines(f.failures.slice().reverse().map(function (x) {     // oldest first: the end is the newest, as in a log
          return (x.open ? '[FAIL] open      ' : '[OK]   resolved  ') + x.when + '  ' + x.stage + '  ' + x.note +
                 (x.open ? '' : '\n         ' + x.status);
        }), 'logs/failures/ - each failure kept until resolved');
        drawFailed(f.tests);
      });
    }
    return api('/api/logs/' + tab.slice(4) + '?lines=1500').then(function (lines) {
      if (state.tab === tab) { showLines(lines, 'logs/last/' + tab.slice(4) + '.log - the last 1500 lines'); }
    });
  }

  // ---------------------------------------------------------------- kept runs
  function drawRecords() {
    var html = '<tr><th></th><th>When</th><th>Run</th><th>Where</th><th>State</th><th class="num">Time</th>' +
               '<th class="num">Peak</th><th class="num">Failed</th><th></th></tr>';
    state.records.forEach(function (r) {
      var cls = { passed: 'ok', failed: 'fail', stopped: 'dim' }[r.state] || '';
      html += '<tr><td><input type="checkbox" data-record="' + esc(r.id) + '"' + (state.recordPick && state.recordPick.indexOf(r.id) >= 0 ? ' checked' : '') +
              '></td><td>' + esc(new Date(r.started * 1000).toLocaleString()) + '</td><td>' + esc(r.label) + '</td><td>' + esc(r.where) +
              '</td><td class="' + cls + '">' + esc(r.state) + '</td><td class="num">' + span(r.seconds) + '</td><td class="num">' +
              (r.peak ? bytes(r.peak) : '-') + '</td><td class="num">' + (r.failed || []).length + '</td><td><button data-open="' + esc(r.id) + '">Open</button></td></tr>';
    });
    $('records').innerHTML = state.records.length ? html : '<tr><td class="empty">No run kept yet - each finished run is kept here.</td></tr>';
    $('compare').disabled = (state.recordPick || []).length !== 2;
  }
  $('records').addEventListener('click', function (e) {
    var box = e.target.closest('input[data-record]'), open = e.target.closest('button[data-open]');
    state.recordPick = state.recordPick || [];
    if (box) {
      state.recordPick = state.recordPick.filter(function (x) { return x !== box.dataset.record; });
      if (box.checked) { state.recordPick.push(box.dataset.record); }
      state.recordPick = state.recordPick.slice(-2);
      drawRecords();
    }
    if (open) { state.tab = 'record:' + open.dataset.open; drawTabs(); refreshLog(); }
  });
  $('compare').addEventListener('click', function () {
    var p = state.recordPick.slice().sort();
    api('/api/compare?a=' + encodeURIComponent(p[0]) + '&b=' + encodeURIComponent(p[1])).then(function (c) {
      $('compare-out').textContent = c.a.label + ' -> ' + c.b.label + ': time ' + (c.seconds >= 0 ? '+' : '') + c.seconds + ' s, peak ' +
        (c.peak >= 0 ? '+' : '-') + bytes(Math.abs(c.peak)) + ', now failing ' + c.now_failing.length + ', now passing ' + c.now_passing.length +
        (c.now_failing.length ? ' (' + c.now_failing.slice(0, 3).join(', ') + ')' : '');
    }).catch(function (e) { banner(e.message); });
  });

  // ---------------------------------------------------------------- page 2: charts
  function lineChart(svgId, series, opts) {
    var svg = $(svgId), W = opts.w, H = opts.h, L = 52, R = 10, T = 8, B = 22;
    var n = series[0].data.length;
    if (n < 2) { svg.innerHTML = '<text x="' + L + '" y="' + (H / 2) + '">' + esc(opts.empty || 'gathering data...') + '</text>'; return; }
    var max = opts.max, min = opts.min || 0;
    function X(i) { return L + (W - L - R) * i / (n - 1); }
    function Y(v) { return T + (H - T - B) * (1 - (v - min) / ((max - min) || 1)); }
    var html = '';
    for (var g = 0; g <= 4; g++) {
      var v = min + (max - min) * g / 4, y = Y(v);
      html += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y + '" y2="' + y + '" stroke="#34363c" stroke-width="1"/>';
      html += '<text x="' + (L - 6) + '" y="' + (y + 4) + '" text-anchor="end">' + esc(opts.fmt(v)) + '</text>';
    }
    html += '<text x="' + L + '" y="' + (H - 4) + '">' + esc(opts.left) + '</text>';
    html += '<text x="' + (W - R) + '" y="' + (H - 4) + '" text-anchor="end">' + esc(opts.right) + '</text>';
    series.forEach(function (s) {
      var d = s.data.map(function (v, i) { return (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(v).toFixed(1); }).join(' ');
      html += '<path d="' + d + '" fill="none" stroke="' + s.color + '" stroke-width="2" stroke-linejoin="round"/>';
    });
    html += '<line class="cross" y1="' + T + '" y2="' + (H - B) + '" stroke="#8b8e96" stroke-width="1" visibility="hidden"/>';
    html += '<rect class="hit" x="' + L + '" y="' + T + '" width="' + (W - L - R) + '" height="' + (H - T - B) + '" fill="transparent"/>';
    svg.innerHTML = html;
    var tip = svg.parentNode.querySelector('.tip'), cross = svg.querySelector('.cross'), hit = svg.querySelector('.hit');
    hit.addEventListener('mousemove', function (e) {
      var box = svg.getBoundingClientRect(), px = (e.clientX - box.left) * W / box.width;
      var i = Math.max(0, Math.min(n - 1, Math.round((px - L) / (W - L - R) * (n - 1))));
      cross.setAttribute('x1', X(i)); cross.setAttribute('x2', X(i)); cross.setAttribute('visibility', 'visible');
      tip.innerHTML = '<b>' + esc(opts.at(i)) + '</b><br>' + series.map(function (s) {
        return '<i class="key ' + s.cls + '"></i>' + esc(s.name) + ': ' + esc(opts.fmt(s.data[i]));
      }).join('<br>');
      var card = svg.parentNode.getBoundingClientRect();
      tip.style.display = 'block';
      var z = zoom();     // the box is measured on the screen; the tip is placed inside the zoomed page
      tip.style.left = Math.min((e.clientX - card.left) / z + 14, card.width / z - 180) + 'px';
      tip.style.top = ((e.clientY - card.top) / z - 10) + 'px';
    });
    hit.addEventListener('mouseleave', function () { cross.setAttribute('visibility', 'hidden'); tip.style.display = 'none'; });
  }

  function drawSpecs(fp) {
    var m = state.machine || {}, h = fp.history || [], last = h[h.length - 1] || {};
    if (!m.psutil) { banner('psutil is not installed - no CPU or memory figures (pip install -r tools/debugger/requirements.txt).'); }
    $('t-cpu').textContent = last.cpu != null ? Math.round(last.cpu) + '%' : '-';
    $('t-cores').textContent = (m.cores || '?') + ' logical cores' + (m.physical_cores ? ', ' + m.physical_cores + ' physical' : '');
    $('m-cpu').style.width = (last.cpu || 0) + '%';
    $('t-mem').textContent = bytes(last.memory);
    $('t-memof').textContent = m.memory_total ? 'of ' + bytes(m.memory_total) + ' (' + Math.round(100 * last.memory / m.memory_total) + '%)' : '-';
    $('m-mem').style.width = m.memory_total ? (100 * last.memory / m.memory_total) + '%' : '0';
    var going = state.runs.filter(function (r) { return r.state === 'running'; });
    $('t-rcpu').textContent = going.length ? Math.round(last.run_cpu || 0) + '%' : '-';
    $('t-rwhat').textContent = going.length ? going.map(function (r) { return r.label + ', ' + r.where; }).join('; ') : 'no run going';
    $('m-rcpu').style.width = (last.run_cpu || 0) + '%';
    $('t-rmem').textContent = going.length ? bytes(last.run_memory) : '-';
    var peak = Math.max.apply(null, [0].concat(going.map(function (r) { return r.peak || 0; })));
    $('t-rpeak').textContent = peak ? 'largest process this run ' + bytes(peak) : '-';
    $('m-rmem').style.width = m.memory_total ? (100 * (last.run_memory || 0) / m.memory_total) + '%' : '0';
    $('t-own').textContent = bytes(last.own_memory);
    $('t-owncpu').textContent = last.own_cpu != null ? last.own_cpu + '% CPU' : '-';

    var n = h.length, ago = function (i) { var s = Math.round(h[n - 1].t - h[i].t); return s ? s + ' s ago' : 'now'; };
    var left = n > 1 ? Math.round((h[n - 1].t - h[0].t) / 60 * 10) / 10 + ' min ago' : '';
    lineChart('cpu', [{ name: 'Whole PC', color: '#338ced', cls: 'c1', data: h.map(function (p) { return p.cpu; }) },
                      { name: 'The runs', color: '#e76624', cls: 'c2', data: h.map(function (p) { return p.run_cpu; }) },
                      { name: 'Dev Admin', color: '#00a888', cls: 'c3', data: h.map(function (p) { return p.own_cpu; }) }],
              { w: 560, h: 170, max: 100, fmt: function (v) { return Math.round(v) + '%'; }, left: left, right: 'now', at: ago });
    var top = m.memory_total ? m.memory_total / 1073741824 : 16;
    lineChart('mem', [{ name: 'Whole PC', color: '#338ced', cls: 'c1', data: h.map(function (p) { return p.memory / 1073741824; }) },
                      { name: 'The runs', color: '#e76624', cls: 'c2', data: h.map(function (p) { return p.run_memory / 1073741824; }) },
                      { name: 'Dev Admin', color: '#00a888', cls: 'c3', data: h.map(function (p) { return p.own_memory / 1073741824; }) }],
              { w: 560, h: 170, max: Math.ceil(top), fmt: function (v) { return v.toFixed(1) + ' GB'; }, left: left, right: 'now', at: ago });

    var t = m.tools || {}, pc = [['System', m.system], ['CPU', (m.cpu_name || '') + ' - ' + (m.cores || '?') + ' logical cores'],
      ['Memory', bytes(m.memory_total)], ['Data folder', state.status.data_folder + ' - free ' + bytes(m.data_free)],
      ['Docker', (state.docker || {}).running ? 'running' : ((state.docker || {}).note || '-')], ['Tools', 'GCC ' + (t.gcc || '?') + ', Python ' + (t.python || '?')]];
    $('pc').innerHTML = pc.map(function (r) { return '<tr><td class="dim">' + esc(r[0]) + '</td><td class="cmd">' + esc(r[1]) + '</td></tr>'; }).join('');

    var rows = '<tr><th>Process</th><th class="num">CPU</th><th class="num">Memory</th><th class="num">Peak</th></tr>', any = false;
    Object.keys(fp.processes || {}).forEach(function (id) {
      fp.processes[id].forEach(function (p) {
        any = true;
        rows += '<tr><td class="cmd">' + esc(p.cmd || p.name) + '</td><td class="num">' + p.cpu + '%</td><td class="num">' +
                bytes(p.memory) + '</td><td class="num">' + bytes(p.peak) + '</td></tr>';
      });
    });
    var own = fp.own || {};
    rows += '<tr><td class="cmd">the Dev Admin itself</td><td class="num">' + (own.own_cpu != null ? own.own_cpu + '%' : '-') +
            '</td><td class="num">' + bytes(own.own_memory) + '</td><td class="num"></td></tr>';
    $('procs').innerHTML = rows + (any ? '' : '<tr><td class="empty" colspan="4">No run going - start one on the first page.</td></tr>');
  }

  function drawTrail() {
    var t = state.trail;
    if (!t) { return; }
    var select = $('trail-program'), keep = select.value;
    var keys = t.summary.map(function (s) { return s.program + ' | ' + s.where; });
    select.innerHTML = keys.length ? keys.map(function (k) { return '<option' + (k === keep ? ' selected' : '') + '>' + esc(k) + '</option>'; }).join('')
                                   : '<option>(none yet)</option>';
    var chosen = select.value.split(' | ');
    var points = t.items.filter(function (i) { return i.program === chosen[0] && i.where === chosen[1]; }).slice(-200);
    var peaks = points.map(function (p) { return p.peak / 1048576; });
    var hi = Math.max.apply(null, [1].concat(peaks)), lo = Math.min.apply(null, [hi].concat(peaks));
    lineChart('trail', [{ name: 'Peak', color: '#338ced', cls: 'c1', data: peaks }],
              { w: 1180, h: 190, min: Math.max(0, Math.floor(lo * 0.9)), max: Math.ceil(hi * 1.05) || 1,
                fmt: function (v) { return v.toFixed(v < 10 ? 1 : 0) + ' MB'; }, empty: 'No trail yet - run the checks or Selfhost from the first page; each adds a point.',
                left: points.length ? 'run 1 (' + points[0].when.slice(0, 10) + ')' : '', right: points.length ? 'run ' + points.length + ' (' + points[points.length - 1].when.slice(0, 10) + ')' : '',
                at: function (i) { return 'run ' + (i + 1) + ' - ' + points[i].when.replace('T', ' '); } });
    $('trail-points').classList.toggle('hidden', !$('trail-table').checked);
    $('trail-points-table').innerHTML = '<tr><th>When</th><th>What</th><th class="num">Peak</th><th class="num">Seconds</th></tr>' +
      points.slice().reverse().map(function (p) {
        return '<tr><td>' + esc(p.when.replace('T', ' ')) + '</td><td>' + esc(p.what) + '</td><td class="num">' + bytes(p.peak) + '</td><td class="num">' + p.seconds + '</td></tr>';
      }).join('');
    $('trail-summary').innerHTML = '<tr><th>Program</th><th>Where</th><th class="num">Last peak</th><th class="num">Before</th><th class="num">Change</th><th class="num">Runs kept</th></tr>' +
      t.summary.map(function (s) {
        var warn = s.change != null && s.change > 10;
        return '<tr><td>' + esc(s.program) + '</td><td>' + esc(s.where) + '</td><td class="num">' + bytes(s.last) + '</td><td class="num">' +
               (s.before ? bytes(s.before) : '-') + '</td><td class="num' + (warn ? ' fail' : '') + '">' + (s.change == null ? '-' : (s.change > 0 ? '+' : '') + s.change + '%' + (warn ? ' - check' : '')) +
               '</td><td class="num">' + s.runs + '</td></tr>';
      }).join('');
  }
  $('trail-program').addEventListener('change', drawTrail);
  $('trail-table').addEventListener('change', drawTrail);
  $('csv').addEventListener('click', function () {
    if (!state.trail) { return; }
    var rows = [['when', 'program', 'what', 'where', 'peak_bytes', 'seconds']].concat(state.trail.items.map(function (i) {
      return [i.when, i.program, i.what, i.where, i.peak, i.seconds];
    }));
    var text = rows.map(function (r) { return r.map(function (c) { return '"' + String(c == null ? '' : c).replace(/"/g, '""') + '"'; }).join(','); }).join('\r\n');
    var a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], { type: 'text/csv' }));
    a.download = 'fusion-memory-trail.csv';
    a.click();
  });

  // ---------------------------------------------------------------- the refresh loop
  var timer = null, busy = false;
  function refresh(now) {
    if (busy) { return; }
    busy = true;
    var slow = now || Date.now() - state.slowAt > 10000;       // Docker, WSL, the machine, the trail: every 10 s
    var asks = [api('/api/status'), api('/api/runs')];
    if (slow) { asks.push(api('/api/docker'), api('/api/wsl'), api('/api/machine'), api('/api/records'), api('/api/failures')); }
    Promise.all(asks).then(function (r) {
      banner('');
      state.status = r[0]; state.runs = r[1];
      $('repo').textContent = r[0].repo; $('datafolder').textContent = r[0].data_folder;
      if (slow) {
        state.slowAt = Date.now();
        state.docker = r[2]; state.wsl = r[3]; state.machine = r[4]; state.records = r[5];
        state.failed = r[6].tests;
        state.failuresOpen = r[6].failures.filter(function (f) { return f.open; }).length;
        drawSystems(); drawRecords();
        ((state.docker || {}).containers || []).forEach(function (c) {
          if (/^fusion-linux-\d+$/.test(c.name)) { api('/api/docker/' + c.name + '/busiest').then(function (b) { state.busiest[c.name] = b; }); }
        });
      }
      drawButtons(); drawRunning(); drawTabs();
      $('updated').textContent = new Date().toLocaleTimeString();
      var more = [];
      if (state.page === 'runs') { more.push(refreshLog()); }
      if (state.page === 'specs') {
        more.push(api('/api/footprint').then(drawSpecs));
        if (slow || !state.trail) { more.push(api('/api/trail').then(function (t) { state.trail = t; drawTrail(); })); }
      }
      return Promise.all(more);
    }).catch(function (e) { banner('The backend did not answer: ' + e.message); })
      .then(function () { busy = false; });
  }
  function schedule() {
    clearInterval(timer);
    if (!state.paused) { timer = setInterval(refresh, Math.max(1, state.every) * 1000); }
  }
  $('every').addEventListener('change', function () { state.every = parseInt($('every').value, 10) || 2; schedule(); });
  $('pause').addEventListener('click', function () {
    state.paused = !state.paused; $('pause').textContent = state.paused ? 'Resume' : 'Pause'; schedule();
  });
  $('refresh').addEventListener('click', function () { refresh(true); });

  api('/api/commands').then(function (c) { state.commands = c; return api('/api/examples'); }).then(function (ex) {
    $('example').innerHTML = ex.map(function (n) { return '<option' + (n === 'wordcount' ? ' selected' : '') + '>' + esc(n) + '</option>'; }).join('');
    return api('/api/status');
  }).then(function (s) {
    state.every = s.refresh || 2; $('every').value = state.every;
    if (firstPage === 'specs') { document.querySelector('.page-tab[data-page="specs"]').click(); } else { refresh(true); }
    schedule();
  }).catch(function (e) { banner('The backend did not answer: ' + e.message); });
})();
