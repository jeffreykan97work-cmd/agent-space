/* 同事館 — office front-end. No frameworks, no CDN, all untrusted text escaped. */
(() => {
  'use strict';

  const API = '/office/api/snapshot';
  const POLL_MS = 7000;
  const HK_TZ = 'Asia/Hong_Kong';
  const STORAGE_LINES = 'atelier.lines';
  const STORAGE_AGENT = 'atelier.agent';

  const STATIONS = {
    muse:              { x: 94,  y: 116, w: 206, h: 282, z: 2, row: 'back',  delay: 290 },
    hermes:            { x: 486, y: 96,  w: 228, h: 304, z: 2, row: 'back',  delay: 80 },
    'deepseek-harness':{ x: 895, y: 118, w: 210, h: 286, z: 2, row: 'back',  delay: 370 },
    antigravity:       { x: 55,  y: 388, w: 230, h: 316, z: 4, row: 'front', delay: 30 },
    claude:            { x: 318, y: 418, w: 224, h: 302, z: 4, row: 'front', delay: 160 },
    gemini:            { x: 573, y: 418, w: 224, h: 302, z: 4, row: 'front', delay: 220 },
    grok:              { x: 858, y: 390, w: 226, h: 316, z: 4, row: 'front', delay: 320 },
  };

  const STATE_LABEL = {
    doing: '當值中', done: '已交更', blocked: '要幫手', idle: '待命中',
    stale: '等緊更新', pending: '等待接線', unlinked: '未報到',
  };
  const EVENT_LABEL = { doing: '開始', done: '完成', blocked: '受阻', idle: '待命' };
  const RAW_LABEL = { doing: '做緊', done: '完成', blocked: '受阻', idle: '待命' };

  const state = {
    snapshot: null,
    agents: [],
    agentMap: new Map(),
    systemMap: new Map(),
    selectedId: null,
    view: 'office',
    linesOn: true,
    loading: false,
    firstLoadDone: false,
    didInitialCenter: false,
    lastSuccessAt: 0,
    sigs: { profile: '', stations: '', activity: '', systems: '', roster: '' },
    toastTimer: null,
    hideToastTimer: null,
    loadingAnnounced: false,
  };

  const dom = {};
  const byId = (id) => document.getElementById(id);

  function esc(value) {
    return String(value ?? '').replace(/[&<>"']/g, (ch) => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
    }[ch]));
  }

  function safeColor(value, fallback) {
    return /^#[0-9a-fA-F]{6}$/.test(String(value || '')) ? value : fallback;
  }

  function isHttpUrl(value) {
    try {
      const u = new URL(String(value), window.location.origin);
      return u.protocol === 'http:' || u.protocol === 'https:';
    } catch (_) { return false; }
  }

  function asset(path) { return '/office/assets/' + path; }
  function avatarSrc(id) { return asset('avatars/' + encodeURIComponent(id) + '.svg'); }
  function stationSrc(id) { return asset('stations/' + encodeURIComponent(id) + '.svg'); }

  function chars(value) { return Array.from(String(value ?? '')); }
  function shortText(value, limit) {
    const list = chars(String(value ?? '').replace(/\s+/g, ' ').trim());
    return list.length > limit ? list.slice(0, Math.max(1, limit - 1)).join('') + '…' : list.join('');
  }

  function statePill(st, label) {
    return `<span class="state-pill" data-state="${esc(st)}"><i></i>${esc(label || STATE_LABEL[st] || st)}</span>`;
  }

  function parseDate(value) {
    if (!value) return null;
    const d = new Date(value);
    return Number.isNaN(d.getTime()) ? null : d;
  }

  function hkDateKey(d) {
    return new Intl.DateTimeFormat('en-CA', { timeZone: HK_TZ, year: 'numeric', month: '2-digit', day: '2-digit' }).format(d);
  }

  function hkTime(d, withSeconds = false) {
    return new Intl.DateTimeFormat('en-GB', {
      timeZone: HK_TZ, hour: '2-digit', minute: '2-digit', second: withSeconds ? '2-digit' : undefined, hour12: false,
    }).format(d);
  }

  function relTime(value, nowMs = Date.now()) {
    const d = parseDate(value);
    if (!d) return '未有時間';
    const sec = Math.max(0, Math.floor((nowMs - d.getTime()) / 1000));
    if (sec < 45) return '啱啱';
    const min = Math.floor(sec / 60);
    if (min < 60) return `${min} 分鐘前`;
    const hr = Math.floor(min / 60);
    if (hr < 24) return `${hr} 小時前`;
    const day = Math.floor(hr / 24);
    if (day === 1) return '昨日';
    if (day < 7) return `${day} 日前`;
    return new Intl.DateTimeFormat('zh-HK', { timeZone: HK_TZ, month: 'numeric', day: 'numeric' }).format(d);
  }

  function stamp(value) {
    const d = parseDate(value);
    if (!d) return '';
    return new Intl.DateTimeFormat('zh-HK', {
      timeZone: HK_TZ, month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hour12: false,
    }).format(d).replace(/\//g, '/');
  }

  function eventTime(value) {
    const d = parseDate(value);
    if (!d) return '';
    const today = hkDateKey(new Date());
    const dayKey = hkDateKey(d);
    if (dayKey === today) return hkTime(d);
    const y = new Date(Date.now() - 24 * 3600 * 1000);
    if (dayKey === hkDateKey(y)) return `昨日 ${hkTime(d)}`;
    return stamp(d);
  }

  function systemFor(agent) {
    return agent && agent.systemId ? state.systemMap.get(agent.systemId) : null;
  }

  function agentSort(a, b) {
    const order = { doing: 0, blocked: 1, done: 2, idle: 3, stale: 4, pending: 5, unlinked: 6 };
    return (order[a.state] ?? 9) - (order[b.state] ?? 9);
  }

  function getAgent(id) { return state.agentMap.get(id) || null; }
  function getSelected() { return getAgent(state.selectedId); }

  function isNarrow() { return window.innerWidth <= 900; }

  /* ── Setup ─────────────────────────────────────────────────────────── */
  function cacheDom() {
    [
      'scene', 'sceneViewport', 'stations', 'sceneLinks', 'sceneLoader', 'linesToggle', 'sceneTitle',
      'profileCard', 'feedList', 'feedMeta', 'systemsList', 'systemsCount', 'rosterGrid', 'rosterView',
      'officeView', 'tabOffice', 'tabRoster', 'syncBtn', 'livePill', 'liveLabel', 'clock', 'offlineBanner',
      'offlineText', 'offlineRetry', 'copyShareBtn', 'dossierDialog', 'dossierInner', 'dossierClose', 'toast',
      'metricDoing', 'metricIdle', 'metricDone', 'metricBlocked', 'metricWaiting',
    ].forEach((id) => { dom[id] = byId(id); });
    dom.sceneCard = dom.scene.closest('.scene-card');
  }

  function init() {
    cacheDom();
    try {
      const saved = localStorage.getItem(STORAGE_LINES);
      if (saved === '0') state.linesOn = false;
    } catch (_) {}
    try {
      const savedAgent = localStorage.getItem(STORAGE_AGENT);
      if (savedAgent) state.selectedId = savedAgent;
    } catch (_) {}
    state.view = location.hash === '#roster' ? 'roster' : 'office';
    applyLines();
    applyView();
    bindEvents();
    startClock();
    updateScrollHint();
    refresh();
    setInterval(() => {
      if (!document.hidden && !state.loading) refresh();
    }, POLL_MS);
    setInterval(tickRelativeTimes, 30000);
    if (typeof ResizeObserver !== 'undefined') {
      new ResizeObserver(updateScrollHint).observe(dom.sceneViewport);
    } else {
      window.addEventListener('resize', updateScrollHint);
    }
  }

  function bindEvents() {
    dom.tabOffice.addEventListener('click', () => setView('office'));
    dom.tabRoster.addEventListener('click', () => setView('roster'));
    [dom.tabOffice, dom.tabRoster].forEach((tab) => {
      tab.addEventListener('keydown', (event) => {
        if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
        event.preventDefault();
        const next = tab === dom.tabOffice ? dom.tabRoster : dom.tabOffice;
        next.focus();
        next.click();
      });
    });

    dom.stations.addEventListener('click', (event) => {
      const station = event.target.closest('.station');
      if (station && station.dataset.agent) selectAgent(station.dataset.agent);
    });

    dom.feedList.addEventListener('click', (event) => {
      const item = event.target.closest('.feed-item');
      if (!item || !item.dataset.agent || !state.agentMap.has(item.dataset.agent)) return;
      selectAgent(item.dataset.agent);
      if (isNarrow()) openDossier(item.dataset.agent);
    });

    dom.rosterGrid.addEventListener('click', (event) => {
      const actionEl = event.target.closest('[data-action]');
      const card = event.target.closest('[data-agent]');
      if (!actionEl || !card) return;
      const id = card.dataset.agent;
      if (!state.agentMap.has(id)) return;
      if (actionEl.dataset.action === 'desk') {
        selectAgent(id);
        setView('office');
        window.setTimeout(() => centerStation(id), 80);
      } else if (actionEl.dataset.action === 'dossier') {
        openDossier(id);
      }
    });

    dom.profileCard.addEventListener('click', (event) => {
      const actionEl = event.target.closest('[data-action]');
      if (!actionEl) return;
      if (actionEl.dataset.action === 'dossier' && state.selectedId) openDossier(state.selectedId);
      if (actionEl.dataset.action === 'note-toggle') toggleNote(actionEl);
    });

    dom.dossierInner.addEventListener('click', async (event) => {
      const copyEl = event.target.closest('[data-copy]');
      if (!copyEl) return;
      const ok = await copyText(copyEl.dataset.copy);
      showToast(ok ? '已複製產出路徑' : '未能複製，請手動選取文字');
    });

    dom.dossierClose.addEventListener('click', () => closeDossier());
    dom.dossierDialog.addEventListener('close', () => {
      document.body.classList.remove('modal-open');
    });
    dom.dossierDialog.addEventListener('click', (event) => {
      if (event.target === dom.dossierDialog) closeDossier();
    });

    dom.syncBtn.addEventListener('click', () => refresh({ manual: true }));
    dom.offlineRetry.addEventListener('click', () => refresh({ manual: true }));
    dom.linesToggle.addEventListener('click', () => {
      state.linesOn = !state.linesOn;
      applyLines();
      try { localStorage.setItem(STORAGE_LINES, state.linesOn ? '1' : '0'); } catch (_) {}
      showToast(state.linesOn ? '已顯示同事連線圖' : '已收起同事連線圖');
    });

    dom.copyShareBtn.addEventListener('click', async () => {
      const url = (state.snapshot && state.snapshot.shareUrl) || new URL('/office', window.location.origin).href;
      const ok = await copyText(url);
      showToast(ok ? '已複製辦公室分享連結' : '未能自動複製，請從網址列複製');
    });

    dom.systemsList.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-system]');
      if (!btn) return;
      const sys = state.systemMap.get(btn.dataset.system);
      if (!sys) return;
      showToast(`${sys.name}：${sys.online ? '在線' : '離線'} · ${sys.detail}`);
    });

    window.addEventListener('hashchange', () => {
      const view = location.hash === '#roster' ? 'roster' : 'office';
      if (view !== state.view) setView(view, { updateHash: false });
    });
    document.addEventListener('visibilitychange', () => {
      if (!document.hidden && !state.loading) refresh();
    });
    window.addEventListener('resize', updateScrollHint);
  }

  function applyLines() {
    dom.scene.classList.toggle('links-off', !state.linesOn);
    dom.linesToggle.setAttribute('aria-pressed', String(state.linesOn));
  }

  function setView(view, options = {}) {
    const target = view === 'roster' ? 'roster' : 'office';
    state.view = target;
    applyView();
    if (options.updateHash !== false) {
      try {
        const base = location.pathname + location.search;
        history.replaceState(null, '', target === 'roster' ? '#roster' : base);
      } catch (_) {}
    }
    if (target === 'office') updateScrollHint();
  }

  function applyView() {
    const roster = state.view === 'roster';
    dom.officeView.hidden = roster;
    dom.rosterView.hidden = !roster;
    dom.tabOffice.setAttribute('aria-selected', String(!roster));
    dom.tabRoster.setAttribute('aria-selected', String(roster));
    dom.tabOffice.tabIndex = roster ? -1 : 0;
    dom.tabRoster.tabIndex = roster ? 0 : -1;
    document.title = roster ? '同事名冊 · 同事館' : '同事館 · AI 同事虛擬辦公室';
  }

  /* ── Clock ─────────────────────────────────────────────────────────── */
  function startClock() {
    updateClock();
    setInterval(updateClock, 1000);
  }

  function updateClock() {
    const now = new Date();
    dom.clock.textContent = hkTime(now, true);
    dom.clock.dateTime = now.toISOString();
    try {
      dom.clock.title = new Intl.DateTimeFormat('zh-HK', { timeZone: HK_TZ, dateStyle: 'full' }).format(now) + ' · 香港時間';
    } catch (_) {}
  }

  function tickRelativeTimes() {
    document.querySelectorAll('[data-rel]').forEach((el) => {
      el.textContent = relTime(el.dataset.rel);
    });
  }

  /* ── Data refresh ──────────────────────────────────────────────────── */
  async function refresh(options = {}) {
    if (state.loading) return;
    state.loading = true;
    const manual = !!options.manual;
    if (manual) {
      dom.syncBtn.classList.add('is-loading');
      dom.syncBtn.disabled = true;
    }
    if (!state.snapshot) setLive('loading', '連線中');
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), 6500);
    try {
      const response = await fetch(API, {
        cache: 'no-store', signal: controller.signal, headers: { Accept: 'application/json' },
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const snapshot = await response.json();
      if (!snapshot || !Array.isArray(snapshot.agents)) throw new Error('看板資料格式不正確');
      state.snapshot = snapshot;
      state.lastSuccessAt = Date.now();
      state.firstLoadDone = true;
      dom.offlineBanner.hidden = true;
      setLive('live', '即時');
      applySnapshot(snapshot);
      if (manual) showToast('已同步最新看板');
    } catch (error) {
      const reason = error && error.name === 'AbortError' ? '讀取逾時' : (error && error.message ? error.message : '連線失敗');
      setLive('offline', '離線');
      if (state.snapshot) {
        dom.offlineText.textContent = `連線中斷，顯示 ${relTime(new Date(state.lastSuccessAt))} 嘅上次同步資料。`;
      } else {
        dom.offlineText.textContent = '暫時未讀到看板，請檢查連線後再試。';
        renderFirstLoadError(reason);
      }
      dom.offlineBanner.hidden = false;
      if (manual) showToast(`同步失敗：${reason}`);
    } finally {
      window.clearTimeout(timer);
      state.loading = false;
      dom.syncBtn.classList.remove('is-loading');
      dom.syncBtn.disabled = false;
    }
  }

  function setLive(mode, label) {
    dom.livePill.dataset.mode = mode;
    dom.liveLabel.textContent = label;
  }

  function renderFirstLoadError(reason) {
    const loaderP = dom.sceneLoader.querySelector('p');
    if (loaderP) loaderP.textContent = '未能讀取看板，撳右上角「↻」再試。';
    dom.sceneLoader.hidden = false;
    dom.profileCard.innerHTML = `<div class="profile-empty"><p class="eyebrow">NO SIGNAL</p><p>暫時未讀到同事檔案。<br>${esc(reason)}</p></div>`;
    dom.feedList.innerHTML = '<li class="feed-empty">未能載入值班日誌，連線恢復後會自動更新。</li>';
    dom.feedMeta.textContent = '離線';
    dom.rosterGrid.innerHTML = '<p class="feed-empty">未能讀取名冊，請稍後再試。</p>';
  }

  function applySnapshot(snapshot) {
    state.agents = Array.isArray(snapshot.agents) ? snapshot.agents : [];
    state.agentMap = new Map(state.agents.map((a) => [a.id, a]));
    state.systemMap = new Map((snapshot.systems || []).map((s) => [s.id, s]));

    if (!state.selectedId || !state.agentMap.has(state.selectedId)) {
      const first = [...state.agents].sort(agentSort)[0];
      state.selectedId = first ? first.id : (state.agentMap.has('hermes') ? 'hermes' : null);
    }

    renderMetrics(snapshot.stats || {});
    if (!dom.stations.children.length && state.agents.length) buildStations(state.agents);
    if (state.agents.length) dom.sceneLoader.hidden = true;
    updateStations();
    drawLinks(Array.isArray(snapshot.links) ? snapshot.links : []);
    renderProfile();
    renderActivity(Array.isArray(snapshot.activity) ? snapshot.activity : []);
    renderSystems(Array.isArray(snapshot.systems) ? snapshot.systems : []);
    renderRoster();
    updateScrollHint();
    if (!state.didInitialCenter && state.selectedId) {
      state.didInitialCenter = true;
      const targetId = state.selectedId;
      window.requestAnimationFrame(() => centerStation(targetId, false));
    }
  }

  function renderMetrics(stats) {
    dom.metricDoing.textContent = Number(stats.doing || 0);
    dom.metricIdle.textContent = Number(stats.idle || 0);
    dom.metricDone.textContent = Number(stats.done || 0);
    dom.metricBlocked.textContent = Number(stats.blocked || 0);
    dom.metricWaiting.textContent = Number(stats.stale || 0) + Number(stats.pending || 0) + Number(stats.unlinked || 0);
  }

  /* ── Scene stations & links ────────────────────────────────────────── */
  function buildStations(agents) {
    dom.stations.innerHTML = agents
      .filter((agent) => STATIONS[agent.id])
      .map((agent) => {
        const s = STATIONS[agent.id];
        const style = [
          `left:${(s.x / 1200) * 100}%`, `top:${(s.y / 760) * 100}%`,
          `width:${(s.w / 1200) * 100}%`, `height:${(s.h / 760) * 100}%`,
          `--z:${s.z}`, `--delay:${s.delay}ms`,
        ].join(';');
        return `
          <button type="button" class="station station--${s.row}" data-agent="${esc(agent.id)}"
                  aria-pressed="false" style="${style}">
            <span class="station__halo" aria-hidden="true"></span>
            <span class="station__note" aria-hidden="true">
              <span class="typing"><i></i><i></i><i></i></span>
              <span class="note-text"></span>
            </span>
            <img class="station__figure" src="${avatarSrc(agent.id)}" alt="" draggable="false">
            <img class="station__diorama" src="${stationSrc(agent.id)}" alt="" draggable="false">
            <span class="station__plate"><i aria-hidden="true"></i><strong></strong><small></small></span>
          </button>`;
      }).join('');
  }

  function bubbleText(agent, selected) {
    if (!agent) return '';
    if (agent.state === 'doing' || agent.state === 'blocked') return agent.task || agent.stateLabel;
    if (!selected) return '';
    if (agent.state === 'pending') return '等待接線';
    if (agent.state === 'unlinked') return '未報到';
    if (agent.state === 'stale') return '等緊更新';
    if (agent.state === 'done') return '已交更 · ' + (agent.task || '完成');
    return '待命中 · ' + (agent.task || '');
  }

  function updateStations() {
    dom.stations.querySelectorAll('.station').forEach((el) => {
      const agent = getAgent(el.dataset.agent);
      if (!agent) return;
      const selected = agent.id === state.selectedId;
      const live = agent.state === 'doing' || agent.state === 'blocked';
      el.dataset.state = agent.state;
      el.classList.toggle('is-selected', selected);
      el.classList.toggle('is-live', agent.state === 'doing');
      el.setAttribute('aria-pressed', String(selected));
      const plate = el.querySelector('.station__plate');
      if (plate) {
        plate.querySelector('strong').textContent = agent.name || agent.id;
        plate.querySelector('small').textContent = agent.title || '';
      }
      const note = el.querySelector('.station__note');
      const noteText = el.querySelector('.note-text');
      const typing = el.querySelector('.typing');
      const fullText = bubbleText(agent, selected);
      if (note && noteText) {
        noteText.textContent = fullText ? shortText(fullText, 17) : '';
        note.title = fullText || '';
        el.classList.toggle('has-note', !!fullText);
        if (typing) typing.hidden = agent.state !== 'doing';
      }
      el.setAttribute('aria-label', `${agent.name || agent.id}，${agent.title || ''}，${agent.stateLabel}${agent.task ? '，' + shortText(agent.task, 28) : ''}`);
    });
  }

  function stationPoint(id) {
    const s = STATIONS[id];
    if (!s) return null;
    return { x: s.x + s.w * 0.5, y: s.y + s.h * 0.53 };
  }

  function drawLinks(links) {
    while (dom.sceneLinks.firstChild) dom.sceneLinks.removeChild(dom.sceneLinks.firstChild);
    const precedence = { report: 0, handoff: 1, collab: 2 };
    const ordered = [...links].sort((a, b) => (precedence[a.kind] ?? 0) - (precedence[b.kind] ?? 0));
    ordered.forEach((link) => {
      if (!link || !STATIONS[link.from] || !STATIONS[link.to]) return;
      const p1 = stationPoint(link.from);
      const p2 = stationPoint(link.to);
      if (!p1 || !p2) return;
      const kind = ['report', 'handoff', 'collab'].includes(link.kind) ? link.kind : 'report';
      const dist = Math.hypot(p2.x - p1.x, p2.y - p1.y) || 1;
      const bend = (kind === 'report' ? 24 : 42) + Math.min(38, dist * 0.055);
      const mx = (p1.x + p2.x) / 2;
      const my = (p1.y + p2.y) / 2 - bend;
      const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      path.setAttribute('d', `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} Q ${mx.toFixed(1)} ${my.toFixed(1)} ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`);
      path.setAttribute('class', `link link--${kind}${link.active ? ' is-active' : ''}`);
      dom.sceneLinks.appendChild(path);
      if (link.active && kind !== 'report') {
        const dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        dot.setAttribute('cx', p1.x.toFixed(1));
        dot.setAttribute('cy', p1.y.toFixed(1));
        dot.setAttribute('r', '5');
        dot.setAttribute('class', 'link-node link-node--collab');
        dom.sceneLinks.appendChild(dot);
      }
    });
  }

  function selectAgent(id) {
    if (!state.agentMap.has(id)) return;
    if (state.selectedId === id) {
      // Even when staying on the same person, refresh the highlighted bubble (e.g. selecting from log).
      updateStations();
      return;
    }
    state.selectedId = id;
    try { localStorage.setItem(STORAGE_AGENT, id); } catch (_) {}
    updateStations();
    renderProfile();
    ensureStationVisible(id);
  }

  function ensureStationVisible(id) {
    const el = dom.stations.querySelector(`.station[data-agent="${cssEscape(id)}"]`);
    if (!el) return;
    const vp = dom.sceneViewport;
    if (vp.scrollWidth <= vp.clientWidth + 2) return;
    const left = el.offsetLeft;
    const right = left + el.offsetWidth;
    const viewLeft = vp.scrollLeft;
    const viewRight = viewLeft + vp.clientWidth;
    if (left < viewLeft + 12 || right > viewRight - 12) {
      const target = Math.max(0, left + el.offsetWidth / 2 - vp.clientWidth / 2);
      try { vp.scrollTo({ left: target, behavior: 'smooth' }); } catch (_) { vp.scrollLeft = target; }
    }
  }

  function centerStation(id, smooth = true) {
    const el = dom.stations.querySelector(`.station[data-agent="${cssEscape(id)}"]`);
    if (!el) return;
    const vp = dom.sceneViewport;
    const target = Math.max(0, el.offsetLeft + el.offsetWidth / 2 - vp.clientWidth / 2);
    try { vp.scrollTo({ left: target, behavior: smooth ? 'smooth' : 'auto' }); } catch (_) { vp.scrollLeft = target; }
  }

  function cssEscape(value) {
    if (window.CSS && typeof window.CSS.escape === 'function') return window.CSS.escape(value);
    return String(value).replace(/[^a-zA-Z0-9_-]/g, (ch) => '\\' + ch);
  }

  function updateScrollHint() {
    if (!dom.sceneViewport || !dom.sceneCard) return;
    dom.sceneCard.classList.toggle('is-scrollable', dom.sceneViewport.scrollWidth > dom.sceneViewport.clientWidth + 2);
  }

  /* ── Profile card ──────────────────────────────────────────────────── */
  function taskHeading(agent) {
    if (agent.state === 'stale') return '上次任務';
    if (agent.state === 'done') return '最近完成';
    if (agent.state === 'blocked') return '卡住嘅任務';
    if (agent.state === 'doing') return '目前任務';
    return '最近動態';
  }

  function profileSignature(agent) {
    if (!agent) return 'none';
    return JSON.stringify([
      agent.id, agent.state, agent.stateLabel, agent.fresh, agent.task, agent.note, agent.updated,
      agent.artifactCount, agent.integrationLabel, agent.connections || '', agent.updatedTs ? relTime(agent.updated) : '',
    ]);
  }

  function renderProfile(force = false) {
    const agent = getSelected();
    if (!agent) {
      dom.profileCard.innerHTML = '<div class="profile-empty">看板暫時未有同事資料。</div>';
      state.sigs.profile = 'none';
      return;
    }
    const sig = profileSignature(agent);
    if (!force && sig === state.sigs.profile) return;
    state.sigs.profile = sig;

    const soft = safeColor(agent.colorSoft, '#F0D29A');
    const accent = safeColor(agent.color, '#C9892F');
    const total = state.agents.length;
    const idx = String(agent.index || '').padStart(2, '0') || '—';
    const task = agent.task || '未有任務';
    const note = agent.note || '';
    const updatedRel = agent.updated ? relTime(agent.updated) : '未有更新時間';
    const reportTarget = agent.reportsTo && getAgent(agent.reportsTo) ? getAgent(agent.reportsTo).name : null;
    const warnings = [];
    if (agent.state === 'pending') warnings.push(['pending', '未有直接派工通道，暫時只可經共用看板更新。']);
    if (agent.state === 'stale') warnings.push(['stale', `未有新回報；以下係 ${relTime(agent.updated)} 嘅上次紀錄（${RAW_LABEL[agent.status] || agent.status}）。`]);
    if (agent.state === 'unlinked') warnings.push(['unlinked', '看板未有呢位同事嘅回報，狀態未明。']);

    dom.profileCard.dataset.state = agent.state;
    dom.profileCard.style.setProperty('--soft', soft);
    dom.profileCard.style.setProperty('--accent', accent);

    dom.profileCard.innerHTML = `
      <div class="profile-hero" style="--soft:${soft};--accent:${accent}">
        <span class="profile-number" aria-hidden="true">${esc(idx)}</span>
        <div class="profile-copy">
          <p class="eyebrow">同事檔案 · ${esc(idx)} / ${String(total).padStart(2, '0')}</p>
          <div class="profile-status-row">
            ${statePill(agent.state, agent.stateLabel)}
            <span class="updated-time" data-rel="${esc(agent.updated || '')}">${esc(updatedRel)}</span>
          </div>
          <h2 class="profile-name">${esc(agent.name || agent.id)}</h2>
          <p class="profile-latin">${esc(agent.latin || agent.id)}</p>
          <p class="profile-role">${esc(agent.title || '')}${agent.department ? ' · ' + esc(agent.department) : ''}</p>
        </div>
        <img class="profile-art" src="${avatarSrc(agent.id)}" alt="${esc(agent.name || agent.id)}嘅原創角色形象">
      </div>
      <div class="profile-body">
        <p class="profile-motto">“${esc(agent.motto || '')}”</p>
        <p class="profile-bio">${esc(agent.bio || '')}</p>
        ${warnings.map(([wstate, text]) => `<p class="profile-warning" data-state="${esc(wstate)}">${esc(text)}</p>`).join('')}
        <dl class="profile-meta">
          <div><dt>接入</dt><dd>${esc(agent.integrationLabel || '未設定')}</dd></div>
          <div><dt>最近更新</dt><dd>${esc(updatedRel)}${agent.updated ? ' · ' + esc(stamp(agent.updated)) : ''}</dd></div>
          <div><dt>據點</dt><dd>${esc(agent.department || '—')}</dd></div>
          <div><dt>匯報</dt><dd>${esc(reportTarget || '自己主持')}</dd></div>
        </dl>
        <div class="profile-task">
          <div class="task-label"><span>${esc(taskHeading(agent))}</span><span>${esc(agent.updated ? stamp(agent.updated) : '未有紀錄')}</span></div>
          <h3>${esc(task)}</h3>
          ${note ? `<p class="profile-note is-clamped" data-note>${esc(note)}</p><button class="text-btn note-toggle" type="button" data-action="note-toggle" aria-expanded="false" hidden>展開全文 ↓</button>` : ''}
        </div>
        <div class="profile-tags" aria-label="專長">${(agent.strengths || []).map((s) => `<span class="tag">${esc(s)}</span>`).join('')}</div>
        <div class="profile-foot">
          <button class="text-btn" type="button" data-action="dossier">完整檔案 <span aria-hidden="true">↗</span></button>
          <span class="artifact-count">${Number(agent.artifactCount || 0)} 件產出</span>
        </div>
      </div>`;

    setupNoteToggle(dom.profileCard);
  }

  function setupNoteToggle(container) {
    const note = container.querySelector('[data-note]');
    const button = container.querySelector('[data-action="note-toggle"]');
    if (!note || !button) return;
    const overflow = note.scrollHeight > note.clientHeight + 2 || chars(note.textContent).length > 105;
    button.hidden = !overflow;
  }

  function toggleNote(button) {
    const note = button.parentElement.querySelector('[data-note]');
    if (!note) return;
    const expanded = note.classList.toggle('is-clamped') === false;
    button.textContent = expanded ? '收起 ↑' : '展開全文 ↓';
    button.setAttribute('aria-expanded', String(expanded));
  }

  /* ── Activity feed ─────────────────────────────────────────────────── */
  function renderActivity(activity) {
    const known = activity.filter((row) => row && state.agentMap.has(row.agent)).slice(0, 22);
    const sig = JSON.stringify(known.map((row) => [row.ts, row.agent, row.status, row.task]));
    if (sig === state.sigs.activity) return;
    state.sigs.activity = sig;
    if (!known.length) {
      dom.feedList.innerHTML = '<li class="feed-empty">值班日誌暫時未有同事紀錄。</li>';
      dom.feedMeta.textContent = '未有紀錄';
      return;
    }
    dom.feedList.innerHTML = known.map((row) => {
      const agent = getAgent(row.agent);
      const status = EVENT_LABEL[row.status] ? row.status : 'idle';
      const soft = safeColor(agent.colorSoft, '#F0D29A');
      return `
        <li>
          <button class="feed-item" type="button" data-agent="${esc(agent.id)}" data-state="${esc(status)}" style="--soft:${soft}" aria-label="${esc(agent.name)}，${esc(EVENT_LABEL[status])}：${esc(row.task)}">
            <span class="feed-avatar" aria-hidden="true"><img src="${avatarSrc(agent.id)}" alt="" draggable="false"></span>
            <span class="feed-main">
              <span class="feed-top">
                <span class="feed-agent">${esc(agent.name)}</span>
                <span class="feed-event" data-state="${esc(status)}">${esc(EVENT_LABEL[status])}</span>
                <time class="feed-time">${esc(eventTime(row.ts))}</time>
              </span>
              <span class="feed-task">${esc(row.task)}</span>
            </span>
          </button>
        </li>`;
    }).join('');
    dom.feedMeta.textContent = `最新 ${known.length} 筆 · 每 7 秒同步`;
  }

  /* ── Systems ───────────────────────────────────────────────────────── */
  function renderSystems(systems) {
    const sig = JSON.stringify(systems.map((s) => [s.id, s.online, s.detail]));
    if (sig === state.sigs.systems) return;
    state.sigs.systems = sig;
    if (!systems.length) {
      dom.systemsList.innerHTML = '';
      dom.systemsCount.textContent = '未有管線資料';
      return;
    }
    const online = systems.filter((s) => s.online).length;
    dom.systemsCount.textContent = `${online} / ${systems.length} 上線`;
    dom.systemsList.innerHTML = systems.map((sys) => {
      const statusText = sys.online ? '在線' : '離線';
      const title = `${sys.name}：${statusText} · ${sys.detail || ''}（本機埠 ${sys.port || '—'}）`;
      return `<li><button class="system ${sys.online ? 'is-online' : 'is-offline'}" type="button" data-system="${esc(sys.id)}" title="${esc(title)}" aria-label="${esc(title)}"><i aria-hidden="true"></i><b>${esc(sys.name)}</b></button></li>`;
    }).join('');
  }

  /* ── Roster ────────────────────────────────────────────────────────── */
  function systemDotClass(agent) {
    if (agent.integration === 'pending') return 'is-pending';
    const sys = systemFor(agent);
    if (!sys) return '';
    return sys.online ? 'is-online' : 'is-offline';
  }

  function renderRoster() {
    if (!state.agents.length) {
      dom.rosterGrid.innerHTML = '<p class="feed-empty">名冊暫時未有同事。</p>';
      state.sigs.roster = 'empty';
      return;
    }
    const sig = JSON.stringify(state.agents.map((a) => [a.id, a.state, a.stateLabel, a.integrationLabel, systemDotClass(a), a.task]));
    if (sig === state.sigs.roster) return;
    state.sigs.roster = sig;

    dom.rosterGrid.innerHTML = state.agents.map((agent, index) => {
      const soft = safeColor(agent.colorSoft, '#F0D29A');
      const accent = safeColor(agent.color, '#C9892F');
      const sys = systemFor(agent);
      const dot = systemDotClass(agent);
      const channelTitle = agent.connectionNote || agent.integrationLabel || '';
      return `
        <article class="crew-card" data-agent="${esc(agent.id)}" data-state="${esc(agent.state)}" style="--soft:${soft};--accent:${accent};--i:${index}">
          <div class="crew-card__top">
            <span class="crew-card__num" aria-hidden="true">${esc(agent.index || String(index + 1).padStart(2, '0'))}</span>
            ${statePill(agent.state, agent.stateLabel)}
            <img class="crew-card__art" src="${avatarSrc(agent.id)}" alt="${esc(agent.name)}嘅原創角色形象" loading="lazy" draggable="false">
          </div>
          <div class="crew-card__body">
            <p class="crew-latin">${esc(agent.latin || agent.id)}</p>
            <h3 class="crew-name">${esc(agent.name)}<span>${esc(agent.title)}</span></h3>
            <p class="crew-motto">「${esc(agent.motto || '')}」</p>
            <p class="crew-bio">${esc(agent.bio || '')}</p>
            <div class="crew-strengths">${(agent.strengths || []).map((s) => `<span class="tag">${esc(s)}</span>`).join('')}</div>
            <div class="crew-channel" title="${esc(channelTitle)}">
              <span class="crew-channel__dot ${dot}" aria-hidden="true"></span>
              <span>${esc(agent.integrationLabel || '未設定接入')}</span>
            </div>
            <div class="crew-actions">
              <button class="text-btn" type="button" data-action="desk">去佢張枱 <span aria-hidden="true">→</span></button>
              <button class="text-btn" type="button" data-action="dossier">完整檔案</button>
            </div>
          </div>
        </article>`;
    }).join('');
  }

  /* ── Dossier dialog ────────────────────────────────────────────────── */
  function openDossier(id) {
    const agent = getAgent(id);
    if (!agent) return;
    renderDossier(agent);
    if (typeof dom.dossierDialog.showModal === 'function') {
      if (!dom.dossierDialog.open) dom.dossierDialog.showModal();
    } else {
      dom.dossierDialog.setAttribute('open', '');
    }
    document.body.classList.add('modal-open');
  }

  function closeDossier() {
    if (typeof dom.dossierDialog.close === 'function' && dom.dossierDialog.open) dom.dossierDialog.close();
    else dom.dossierDialog.removeAttribute('open');
    document.body.classList.remove('modal-open');
  }

  function renderDossier(agent) {
    dom.dossierDialog.dataset.state = agent.state;
    const soft = safeColor(agent.colorSoft, '#F0D29A');
    const accent = safeColor(agent.color, '#C9892F');
    const sys = systemFor(agent);
    const sysStatus = sys
      ? `<span class="dossier__sys ${sys.online ? 'is-online' : 'is-offline'}" data-state="${sys.online ? 'done' : 'blocked'}" title="${esc(sys.detail || '')}"><i></i><span>${esc(sys.name)} · ${sys.online ? '在線' : '離線'}<small>${esc(sys.detail || '')}</small></span></span>`
      : agent.integration === 'pending'
        ? '<span class="dossier__sys" data-state="pending"><i></i><span>等待直接通道</span></span>'
        : '';
    const updatedRel = agent.updated ? relTime(agent.updated) : '未有更新時間';
    const warnings = [];
    if (agent.state === 'pending') warnings.push('未有直接派工通道，暫時只可經共用看板更新。');
    if (agent.state === 'stale') warnings.push(`未有新回報；以下係 ${relTime(agent.updated)} 嘅上次紀錄（${RAW_LABEL[agent.status] || agent.status}）。`);
    if (agent.state === 'unlinked') warnings.push('看板未有呢位同事嘅回報，狀態未明。');

    const integrationLine = agent.integration !== 'pending' && agent.integrationLabel
      ? `<p style="margin-top:5px;font-size:11px;color:var(--ink-3)">${esc(agent.integrationLabel)}</p>` : '';
    const artifacts = Array.isArray(agent.artifacts) ? agent.artifacts : [];
    const artifactHtml = artifacts.length ? artifacts.map((item) => {
      const kind = item.kind || (item.href ? 'link' : 'file');
      const badge = kind === 'link' ? '鏈' : kind === 'folder' ? '夾' : kind === 'missing' ? '缺' : '檔';
      if (kind === 'link' && isHttpUrl(item.href)) {
        return `<li class="artifact-row"><span class="artifact-kind" aria-hidden="true">${badge}</span><span class="artifact-name"><a href="${esc(item.href)}" target="_blank" rel="noopener noreferrer">${esc(item.label)}</a><small>${esc(item.href)}</small></span></li>`;
      }
      const note = kind === 'missing' ? '本機路徑 · 現時搵唔到' : kind === 'folder' ? '本機資料夾' : '本機檔案';
      return `<li class="artifact-row"><span class="artifact-kind" aria-hidden="true">${badge}</span><span class="artifact-name">${esc(item.label)}<small>${esc(item.path || '')} · ${note}</small></span><button class="artifact-copy" type="button" data-copy="${esc(item.path || '')}">複製路徑</button></li>`;
    }).join('') : '<li class="dossier__empty">暫時未有產出紀錄。</li>';

    const history = Array.isArray(agent.history) ? agent.history : [];
    const historyHtml = history.length ? history.map((row) => {
      const st = EVENT_LABEL[row.status] ? row.status : 'idle';
      return `
        <li>
          <details class="history-row">
            <summary>
              <time>${esc(stamp(row.ts) || '時間不詳')}</time>
              <span class="feed-event" data-state="${esc(st)}">${esc(EVENT_LABEL[st])}</span>
              <span class="history-task">${esc(row.task)}</span>
            </summary>
            <div class="history-row__body">
              ${row.note ? `<p class="dossier__text">${esc(row.note)}</p>` : '<p class="dossier__empty">呢次交接未有備註。</p>'}
              ${row.artifacts && row.artifacts.length ? `<div class="dossier__chips">${row.artifacts.map((label) => `<span class="tag">${esc(label)}</span>`).join('')}</div>` : ''}
            </div>
          </details>
        </li>`;
    }).join('') : '<li class="dossier__empty">暫時未有近期交更紀錄。</li>';

    dom.dossierInner.innerHTML = `
      <div class="dossier__grid">
        <aside class="dossier__aside" style="--soft:${soft};--accent:${accent}">
          <p class="dossier__num">同事檔案 · ${esc(agent.index || '')} / ${String(state.agents.length).padStart(2, '0')}</p>
          <img class="dossier__art" src="${avatarSrc(agent.id)}" alt="${esc(agent.name)}嘅原創角色形象">
          <h2 id="dossierName">${esc(agent.name)}</h2>
          <p class="dossier__latin">${esc(agent.latin || agent.id)}</p>
          <p class="dossier__role">${esc(agent.title || '')} · ${esc(agent.department || '')}</p>
          <p class="dossier__quote">“${esc(agent.motto || '')}”</p>
          ${statePill(agent.state, agent.stateLabel)}
        </aside>
        <div class="dossier__main">
          <section class="dossier__section">
            <div class="dossier__section-head"><h3>人物設定</h3><span>PROFILE</span></div>
            <p class="dossier__text">${esc(agent.bio || '')}</p>
            <div class="dossier__chips">${(agent.strengths || []).map((s) => `<span class="tag">${esc(s)}</span>`).join('')}</div>
          </section>

          <section class="dossier__section">
            <div class="dossier__section-head"><h3>接入方式</h3><span>WIRING</span></div>
            <div class="dossier__connection">
              <div>
                <strong>${esc(agent.connectionTitle || agent.integrationLabel || '共用看板')}</strong>
                <p>${esc(agent.connectionNote || '')}</p>
                ${integrationLine}
              </div>
              ${sysStatus}
            </div>
          </section>

          <section class="dossier__section">
            <div class="dossier__section-head"><h3>${esc(taskHeading(agent))}</h3><span>${esc(agent.updated ? stamp(agent.updated) : '未有紀錄')}</span></div>
            ${warnings.map((text) => `<p class="profile-warning" data-state="${esc(agent.state)}" style="margin-bottom:9px">${esc(text)}</p>`).join('')}
            <h4 class="dossier__task-title">${esc(agent.task || '未有任務')}</h4>
            ${agent.note ? `<p class="dossier__text">${esc(agent.note)}</p>` : '<p class="dossier__empty">未有備註。</p>'}
            <p class="dossier__sub">最近更新 ${esc(updatedRel)}${agent.updated ? ' · ' + esc(stamp(agent.updated)) : ''}</p>
          </section>

          <section class="dossier__section">
            <div class="dossier__section-head"><h3>最近產出</h3><span>${artifacts.length} 件</span></div>
            <ul class="artifact-list">${artifactHtml}</ul>
          </section>

          <section class="dossier__section">
            <div class="dossier__section-head"><h3>近期交更</h3><span>HISTORY</span></div>
            <ol class="history-list">${historyHtml}</ol>
          </section>
        </div>
      </div>`;

    dom.dossierInner.scrollTop = 0;
  }

  /* ── Utilities ─────────────────────────────────────────────────────── */
  async function copyText(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (_) {}
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.left = '-9999px';
      ta.style.top = '0';
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand('copy');
      ta.remove();
      return ok;
    } catch (_) { return false; }
  }

  function showToast(message) {
    const toast = dom.toast;
    window.clearTimeout(state.toastTimer);
    window.clearTimeout(state.hideToastTimer);
    toast.hidden = false;
    toast.textContent = message;
    requestAnimationFrame(() => toast.classList.add('is-visible'));
    state.toastTimer = window.setTimeout(() => {
      toast.classList.remove('is-visible');
      state.hideToastTimer = window.setTimeout(() => { toast.hidden = true; }, 240);
    }, 2300);
  }

  // Small read-only debug surface for automated QA; no private data beyond the public snapshot.
  window.__atelier = {
    refresh, selectAgent, setView, openDossier, closeDossier,
    get snapshot() { return state.snapshot; },
    get selectedId() { return state.selectedId; },
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
