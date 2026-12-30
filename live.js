/* Live rooms: friends on different phones play one board together.
   The host starts a room and shares a link. Everyone protects their own teams blind; the host
   reveals for everyone at once, moves the room to the draft, then to compare.
   Data lives in Firebase (Realtime Database, anonymous sign-in). Config: live-config.js.
   Rules that keep protections hidden until reveal: database.rules.json in this repo.
   Test mode with no Firebase: add ?livetest=1 to the page address (data stays in this browser). */
(function(){
  'use strict';
  const QS = new URLSearchParams(location.search);
  const TEST = QS.get('livetest') === '1';
  const CFG = window.LIVE_CONFIG || null;
  const box = document.getElementById('livebox');
  if (!box || (!CFG && !TEST)) return;              // live play not set up yet: page works as before
  const KEY = 'wnba-live-' + YEAR;                    // this browser's room, name and test id
  // trial: rooms show only with ?live=1, on an invite link (?room=...), or in a browser already in a room
  const inRoom = (() => { try { const o = JSON.parse(localStorage.getItem(KEY) || 'null'); return !!(o && o.room); } catch(e){ return false; } })();
  if (CFG && !TEST && !window.LIVE_PUBLIC && QS.get('live') !== '1' && !QS.get('room') && !inRoom) return;
  const SDK = 'https://www.gstatic.com/firebasejs/10.14.1/';
  const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  const L = { room: null, uid: null, name: null, host: false, pub: null, picks: null, drafts: null, pufas: null,
              last: {}, offs: [], applying: false };
  window.LIVE = L;
  const enc = d => { const o = {}; Object.entries(d || {}).forEach(([k, v]) => o[k.replace('#', '~')] = v); return o; };
  const dec = d => { const o = {}; Object.entries(d || {}).forEach(([k, v]) => o[k.replace('~', '#')] = v); return o; };

  /* ---------- storage: Firebase, or a stand-in for tests ---------- */
  const store = {};
  function loadScript(src){ return new Promise((ok, bad) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = bad; document.head.appendChild(s); }); }
  async function connect(){
    if (store.ready) return;
    if (TEST) {                                         // stand-in served by the test server at /__livetest/
      let id = localStorage.getItem('wnba-livetest-uid');
      if (!id) { id = 'u' + Math.random().toString(36).slice(2, 10); localStorage.setItem('wnba-livetest-uid', id); }
      const get = async p => (await (await fetch('/__livetest/get?path=' + encodeURIComponent(p))).json());
      Object.assign(store, { ready: true, uid: id, get,
        set: async (p, v) => { await fetch('/__livetest/set', { method: 'POST', body: JSON.stringify({ path: p, value: v ?? null }) }); },
        on: (p, cb) => { let last, live = true;
          const tick = async () => { if (!live) return; try { const v = await get(p); const j = JSON.stringify(v);
            if (j !== last) { last = j; cb(v); } } catch(e){} if (live) setTimeout(tick, 250); };
          tick(); return () => { live = false; }; } });
      return;
    }
    await loadScript(SDK + 'firebase-app-compat.js');
    await loadScript(SDK + 'firebase-auth-compat.js');
    await loadScript(SDK + 'firebase-database-compat.js');
    if (!firebase.apps.length) firebase.initializeApp(CFG);
    const cred = await firebase.auth().signInAnonymously();
    const db = firebase.database();
    Object.assign(store, { ready: true, uid: cred.user.uid,
      set: (p, v) => db.ref(p).set(v == null ? null : v),
      get: async p => (await db.ref(p).get()).val(),
      on: (p, cb, err) => { const r = db.ref(p); const h = r.on('value', s => cb(s.val()), e => err && err(e)); return () => r.off('value', h); } });
  }

  /* ---------- helpers ---------- */
  const R = p => `rooms/${L.room}/${p}`;
  const phase = () => (L.pub && L.pub.meta && L.pub.meta.phase) || 'setup';
  const mine = () => TEAMS.filter(t => S.assign[t] === L.name);
  const nameOf = uid => (L.pub && L.pub.people && L.pub.people[uid] && L.pub.people[uid].name) || null;
  const people = () => Object.entries((L.pub && L.pub.people) || {})
    .sort((a, b) => (a[1].at || 0) - (b[1].at || 0)).map(([u, v]) => ({ uid: u, name: v.name }));
  const saveLocal = () => { try { localStorage.setItem(KEY, JSON.stringify({ room: L.room, name: L.name })); } catch(e){} };
  const roomLink = () => location.origin + location.pathname + '?room=' + L.room + (TEST ? '&livetest=1' : '');
  async function put(path, val){            // write only when it changed
    const j = JSON.stringify(val ?? null);
    if (L.last[path] === j) return; L.last[path] = j;
    try { await store.set(R(path), val ?? null); } catch(e){ delete L.last[path]; status('Could not save to the room. Check your connection.'); }
  }

  /* ---------- push this phone's part ---------- */
  L.push = function(){
    if (!L.room || L.applying || !L.pub) return;
    const ph = phase();
    if (L.host){
      put('pub/meta/phase', S.phase === 'done' ? 'done' : S.phase);
      put('pub/assign', S.assign);
      put('pub/canonical', S.canonical || null);
      if (ph === 'setup'){ put('pub/meta/prot', PROT); put('pub/meta/pufa', PUFA_ON);
        put('pub/meta/more', {skip: SKIP || '', cap: !!CAP_ON, rounds: ROUNDS || 1}); }
    }
    if (ph === 'setup' || ph === 'protect'){
      const p = {}; mine().forEach(t => p[t] = [...S.picked[t]]);
      put('picks/' + L.uid, p);
      const d = {}; mine().forEach(t => { if (S.deals && S.deals[t]) d[t] = S.deals[t]; });
      put('deals/' + L.uid, d);
      put('pub/done/' + L.uid, mine().length > 0 && mine().every(t => S.picked[t].size === need(t)));
    }
    if (ph === 'draft'){
      put('drafts/' + L.uid, enc(S.drafts[L.name]));
      put('pufas/' + L.uid, S.pufas[L.name] || null);
      put('pub/drafted/' + L.uid, Object.keys(S.drafts[L.name] || {}).length);
    }
  };

  /* ---------- apply what the room says ---------- */
  function apply(){
    const pub = L.pub; if (!pub || !pub.meta) return;
    L.applying = true;
    try {
      const ps = people();
      S.people = ps.map(p => p.name);
      if (!L.host) S.assign = Object.assign({}, pub.assign || {});
      PROT = pub.meta.prot || PROT; PUFA_ON = pub.meta.pufa !== false;
      if (pub.meta.more){ SKIP = pub.meta.more.skip || ''; CAP_ON = !!pub.meta.more.cap; ROUNDS = pub.meta.more.rounds === 2 ? 2 : 1; }
      S.me = L.name; S.drafter = L.name; S.blindDraft = true;
      if (L.picks) Object.entries(L.picks).forEach(([uid, p]) => {
        const who = nameOf(uid);
        Object.entries(p || {}).forEach(([t, names]) => { if (S.picked[t] && S.assign[t] === who) S.picked[t] = new Set(names || []); });
      });
      if (L.deals) Object.entries(L.deals).forEach(([uid, d]) => {
        const who = nameOf(uid);
        TEAMS.forEach(t => { if (S.assign[t] === who){ if (d && d[t]) S.deals[t] = d[t]; else delete S.deals[t]; } });
      });
      if (L.drafts) Object.entries(L.drafts).forEach(([uid, d]) => { const who = nameOf(uid); if (who && who !== L.name) S.drafts[who] = dec(d); });
      if (L.pufas) Object.entries(L.pufas).forEach(([uid, t]) => { const who = nameOf(uid); if (who && who !== L.name) { if (t) S.pufas[who] = t; else delete S.pufas[who]; } });
      if (pub.canonical) S.canonical = pub.canonical;
      const want = pub.meta.phase || 'setup';
      const sig = JSON.stringify([S.people, S.assign, PROT, PUFA_ON, SKIP, CAP_ON, ROUNDS, want, L.picks, L.deals, L.drafts, L.pufas, S.canonical]);
      if (want !== S.phase) baseSetPhase(want);
      else if (sig !== L.sig){
        if (S.phase === 'setup'){ applyRules(); renderPeople(); }
        else if (S.phase === 'protect' || S.phase === 'reveal'){ renderTeams(); renderLeague(); }
        else if (S.phase === 'draft') renderDraft();
        else renderCompare();
      }
      L.sig = sig;
    } finally { L.applying = false; }
    draw();
  }

  /* ---------- listeners that open up as the room moves on ---------- */
  function listen(){
    L.offs.forEach(f => f()); L.offs = [];
    L.offs.push(store.on(R('pub'), v => {
      const before = phase(); L.pub = v;
      if (!v || !v.meta) { status('This room was not found. It may have been closed.'); return; }
      L.host = v.meta.host === L.uid;
      const now = phase();
      if (now !== before) openReads(now);
      apply();
    }, () => status('Could not read the room.')));
  }
  let readsFor = '';
  function openReads(ph){
    const revealed = ['reveal', 'draft', 'compare', 'done'].includes(ph);
    const compared = ['compare', 'done'].includes(ph);
    const want = (revealed ? 'p' : '') + (compared ? 'd' : '');
    if (want === readsFor) return; readsFor = want;
    if (revealed){
      L.offs.push(store.on(R('picks'), v => { L.picks = v || {}; apply(); }, () => {}));
      L.offs.push(store.on(R('deals'), v => { L.deals = v || {}; apply(); }, () => {}));
    }
    if (compared){
      L.offs.push(store.on(R('drafts'), v => { L.drafts = v || {}; apply(); }, () => {}));
      L.offs.push(store.on(R('pufas'), v => { L.pufas = v || {}; apply(); }, () => {}));
    }
  }

  /* ---------- the board's own controls in a live room ---------- */
  const baseSetPhase = setPhase;
  setPhase = function(p){
    if (L.room && !L.applying && !L.host) { status('The host moves the room to the next step.'); return; }
    if (L.room && p === 'protect') S.me = L.name;
    baseSetPhase(p);
    if (L.room) { L.push(); draw(); }
  };
  const baseRenderPeople = renderPeople;
  renderPeople = function(){ baseRenderPeople(); if (L.room) lockSetup(); };
  function lockSetup(){
    document.querySelectorAll('#plist [data-rm]').forEach(b => b.remove());
    const guest = !L.host;
    document.querySelectorAll('#assigntbl select, #autosplit, #clearsplit, #rprot, #rpufa').forEach(el => el.disabled = guest);
    document.getElementById('startprotect').disabled = guest || !S.people.length;
  }

  const revealBtn = document.getElementById('toreveal'), baseReveal = revealBtn.onclick;
  revealBtn.onclick = function(e){
    if (!L.room || S.phase !== 'protect') return baseReveal.call(this, e);
    const done = (L.pub && L.pub.done) || {}, waiting = people().filter(p => !done[p.uid]).map(p => p.name);
    if (waiting.length && !confirm(`Not done yet: ${waiting.join(', ')}.\n\nReveal anyway?`)) return;
    setPhase('reveal');
  };

  /* ---------- the live panel ---------- */
  function status(msg){ const el = box.querySelector('.lvmsg'); if (el) el.textContent = msg || ''; }
  function draw(){
    document.body.classList.toggle('live-on', !!L.room);
    document.body.classList.toggle('live-guest', !!L.room && !L.host);
    if (!L.room){
      const join = QS.get('room');
      box.innerHTML = join
        ? `<b>Join live room ${esc(join)}</b><div class="row"><input class="lvname" placeholder="Your name" maxlength="30" aria-label="Your name">
           <button class="go lvjoin">Join</button></div><div class="meta lvmsg"></div>`
        : `<b>Playing on separate phones?</b> Start a live room and send friends the link. Everyone protects
           on their own phone, and the reveal happens for everyone at once.
           <div class="row"><input class="lvname" placeholder="Your name" maxlength="30" aria-label="Your name">
           <button class="primary lvstart">Start a live room</button></div><div class="meta lvmsg"></div>`;
      return;
    }
    const ps = people(), done = (L.pub && L.pub.done) || {}, drafted = (L.pub && L.pub.drafted) || {};
    const ph = phase();
    const who = ps.map(p => {
      const mark = ph === 'protect' ? (done[p.uid] ? ' ✓' : '') : ph === 'draft' ? ` (${drafted[p.uid] || 0})` : '';
      return esc(p.name) + (L.pub.meta.host === p.uid ? ' (host)' : '') + mark;
    }).join(', ');
    const next = { setup: 'starts protecting', protect: 'reveals', reveal: 'starts the draft', draft: 'opens the compare step' }[ph];
    const wait = !L.host && next ? `Waiting for the host. The host ${next}.` : '';
    const hostTip = L.host && ph === 'setup' ? 'Wait for everyone to join, assign the teams, then press Start protecting.'
      : L.host && ph === 'protect' ? `${ps.filter(p => done[p.uid]).length} of ${ps.length} done. Press Reveal all when everyone is.` : '';
    box.innerHTML = `<b>Live room ${esc(L.room)}</b> · you're ${esc(L.name)}${L.host ? ', the host' : ''}
      <div class="row"><input class="lvlink" readonly value="${esc(roomLink())}" aria-label="Room link">
      <button class="lvcopy">Copy link</button><button class="lvleave warn">Leave room</button></div>
      <div class="meta">In the room: ${who || 'nobody yet'}</div>
      <div class="meta lvmsg">${esc(wait || hostTip)}</div>`;
  }
  box.addEventListener('click', async e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.classList.contains('lvstart') || b.classList.contains('lvjoin')){
      const name = (box.querySelector('.lvname').value || '').trim().slice(0, 30);
      if (!name) return status('Type your name first.');
      b.disabled = true; status('Connecting...');
      try {
        await connect(); L.uid = store.uid; L.name = name;
        if (b.classList.contains('lvstart')){
          L.room = Array.from({ length: 6 }, () => CODE_CHARS[Math.floor(Math.random() * CODE_CHARS.length)]).join('');
          await store.set(R('pub/meta'), { year: YEAR, host: L.uid, phase: 'setup', prot: PROT, pufa: PUFA_ON, at: Date.now() });
          S.assign = {}; TEAMS.forEach(t => S.picked[t] = new Set()); S.drafts = {}; S.pufas = {};
        } else {
          L.room = QS.get('room').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6);
          const meta = await store.get(R('pub/meta'));
          if (!meta) { L.room = null; b.disabled = false; return status('That room was not found. Check the link.'); }
          if (meta.year !== YEAR) { L.room = null; b.disabled = false; return status(`That room is for the ${meta.year} board.`); }
          const pub = await store.get(R('pub/people')) || {};
          if (Object.entries(pub).some(([u, v]) => u !== L.uid && v.name === name)) { L.room = null; b.disabled = false; return status('Someone in the room already has that name.'); }
        }
        await store.set(R('pub/people/' + L.uid), { name, at: Date.now() });
        saveLocal(); listen();
      } catch(err){ L.room = null; b.disabled = false; status('Could not connect. Check your connection and try again.'); }
    }
    if (b.classList.contains('lvcopy')){
      const el = box.querySelector('.lvlink'); el.select();
      (navigator.clipboard ? navigator.clipboard.writeText(el.value) : Promise.reject()).catch(() => document.execCommand('copy'));
      b.textContent = 'Copied'; setTimeout(() => b.textContent = 'Copy link', 1400);
    }
    if (b.classList.contains('lvleave')){
      if (!confirm('Leave the live room? Your board stays on this phone, but it stops updating.')) return;
      L.offs.forEach(f => f()); L.offs = []; L.room = null; L.pub = null; L.picks = L.deals = L.drafts = L.pufas = null; readsFor = '';
      try { localStorage.removeItem(KEY); } catch(e){}
      history.replaceState(null, '', location.pathname + (TEST ? '?livetest=1' : '')); draw(); renderPeople();
    }
  });
  box.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.classList.contains('lvname')) box.querySelector('.lvstart, .lvjoin').click(); });

  /* ---------- come back to the room after a reload ---------- */
  (async () => {
    let saved = null; try { saved = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch(e){}
    const linkRoom = (QS.get('room') || '').toUpperCase();
    if (saved && saved.room && (!linkRoom || linkRoom === saved.room)){
      try { await connect(); L.uid = store.uid; L.name = saved.name; L.room = saved.room;
            if (!(await store.get(R('pub/meta')))) throw 0; listen(); }
      catch(e){ L.room = null; try { localStorage.removeItem(KEY); } catch(_){} }
    }
    draw();
  })();
})();
