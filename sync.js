/* Cloud sync of study progress (finished modules, solved problems, reading spot) through Supabase.
   Optional: when /api/config has no Supabase settings, the page keeps using this browser's storage only.
   index.html calls MCGSync(hooks) and then MCGSync.touch() whenever progress changes. */
(function () {
  'use strict';
  var SDK = [
    '/vendor/supabase-2.120.0.js',   // self-hosted copy (MIT), CDNs as fallback
    'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.120.0/dist/umd/supabase.js',
    'https://unpkg.com/@supabase/supabase-js@2.120.0/dist/umd/supabase.js'
  ];
  var TABLE = 'study_progress';

  function loadScript(urls) {
    return new Promise(function (res, rej) {
      (function next(i) {
        if (i >= urls.length) { rej(new Error('Supabase library did not load')); return; }
        var s = document.createElement('script');
        s.src = urls[i]; s.async = true;
        s.onload = function () { window.supabase && window.supabase.createClient ? res(window.supabase) : next(i + 1); };
        s.onerror = function () { s.remove(); next(i + 1); };
        document.head.appendChild(s);
      })(0);
    });
  }
  function union(a, b) { var o = {}, k; for (k in (a || {})) if (a[k]) o[k] = 1; for (k in (b || {})) if (b[k]) o[k] = 1; return o; }

  /* hooks: { read() -> {done, solved, spot}, apply({done, solved, spot}), store, toast } */
  function MCGSync(h) {
    var row = document.getElementById('sync-row'), ctl = document.getElementById('sync-ctl'), st = document.getElementById('sync-status');
    var home = document.getElementById('sync-home'), homeTx = document.getElementById('sync-home-text');
    var configured = false, failed = '';
    var client = null, user = null, timer = null, busy = false, again = false, sentTo = '';
    var meta = h.store.get('sync', { user: null, dirty: true });

    function saveMeta() { h.store.set('sync', meta); }
    function status(t) { if (st) st.textContent = t; }
    function homeText(t) { if (home) home.hidden = !configured; if (homeTx) homeTx.textContent = t; }
    function render() {
      if (!row) return;
      row.hidden = !configured;
      if (!configured) { homeText(''); return; }
      if (!client) {
        status(failed ? 'Cloud sync could not start: ' + failed + '. Progress is kept in this browser.' : 'Connecting to cloud sync…');
        ctl.innerHTML = '';
        homeText(failed ? 'Cloud sync is unavailable right now' : 'Connecting to cloud sync…');
        return;
      }
      homeText(user ? 'Synced to ' + (user.email || 'your account') : 'Saved in this browser only. Sign in to sync across devices.');
      if (user) {
        status('Signed in as ' + (user.email || 'you') + '. Finished modules and solved problems are saved to your account and follow you to other devices.');
        ctl.innerHTML = '<button class="btn small" type="button" data-sync="now">Sync now</button> <button class="btn small" type="button" data-sync="out">Sign out</button>';
      } else if (sentTo) {
        status('Check ' + sentTo + ' for the sign-in email. Open its link in this browser, or type the code from it here.');
        ctl.innerHTML = '<form data-sync-form="code" class="syncform"><input type="text" inputmode="numeric" autocomplete="one-time-code" name="code" placeholder="Code" aria-label="Code from the email" required> <button class="btn small" type="submit">Verify</button> <button class="btn small" type="button" data-sync="back">Back</button></form>';
      } else {
        status('Sign in with your email to save progress to your account and keep it in step across devices. Without signing in it stays in this browser.');
        ctl.innerHTML = '<form data-sync-form="email" class="syncform"><input type="email" autocomplete="email" name="email" placeholder="you@example.com" aria-label="Email" required> <button class="btn small" type="submit">Send sign-in email</button></form>';
      }
    }

    function push() {
      if (!client || !user) return Promise.resolve();
      if (busy) { again = true; return Promise.resolve(); }
      busy = true; again = false;
      var d = h.read(), uid = user.id;
      return client.from(TABLE).upsert({ user_id: uid, done: d.done || {}, solved: d.solved || {}, spot: d.spot || null }, { onConflict: 'user_id' })
        .then(function (r) {
          if (r.error) throw r.error;
          if (user && user.id === uid && !again) { meta = { user: uid, dirty: false }; saveMeta(); }
        })
        .catch(function (e) { status('Could not save to your account (' + (e.message || e) + '). Progress is kept in this browser and will be sent again.'); })
        .then(function () { busy = false; if (again) push(); });
    }

    function pull() {
      if (!client || !user) return Promise.resolve();
      var uid = user.id;
      return client.from(TABLE).select('done, solved, spot').eq('user_id', uid).maybeSingle()
        .then(function (r) {
          if (r.error) throw r.error;
          if (!user || user.id !== uid) return;
          var remote = r.data;
          if (!remote) return push();
          if (meta.dirty || meta.user !== uid) {
            // local marks that were never saved to this account: keep both sides
            var loc = h.read();
            h.apply({ done: union(remote.done, loc.done), solved: union(remote.solved, loc.solved), spot: loc.spot || remote.spot || null });
            return push();
          }
          h.apply({ done: remote.done || {}, solved: remote.solved || {}, spot: remote.spot || null });
        })
        .catch(function (e) { status('Could not load from your account (' + (e.message || e) + ').'); });
    }

    function setUser(u) {
      var id = u ? u.id : null, was = user ? user.id : null;
      user = u || null;
      if (id) sentTo = '';
      render();
      if (id && id !== was) pull();
    }

    MCGSync.touch = function () {
      meta.dirty = true; saveMeta();
      clearTimeout(timer); timer = setTimeout(push, 1500);
    };

    if (ctl) {
      ctl.addEventListener('submit', function (e) {
        var f = e.target.closest('[data-sync-form]'); if (!f || !client) return;
        e.preventDefault();
        var btn = f.querySelector('button[type=submit]'); btn.disabled = true;
        if (f.getAttribute('data-sync-form') === 'email') {
          var email = f.email.value.trim();
          client.auth.signInWithOtp({ email: email, options: { emailRedirectTo: location.origin + location.pathname } })
            .then(function (r) { if (r.error) throw r.error; sentTo = email; render(); })
            .catch(function (er) { btn.disabled = false; h.toast('Sign-in email was not sent: ' + (er.message || er)); });
        } else {
          client.auth.verifyOtp({ email: sentTo, token: f.code.value.trim(), type: 'email' })
            .then(function (r) { if (r.error) throw r.error; h.toast('Signed in'); })
            .catch(function (er) { btn.disabled = false; h.toast('That code did not work: ' + (er.message || er)); });
        }
      });
      ctl.addEventListener('click', function (e) {
        var b = e.target.closest('[data-sync]'); if (!b || !client) return;
        var a = b.getAttribute('data-sync');
        if (a === 'now') { b.disabled = true; (meta.dirty ? push() : pull()).then(function () { b.disabled = false; h.toast('Progress synced'); }); }
        else if (a === 'out') { (meta.dirty ? push() : Promise.resolve()).then(function () { return client.auth.signOut(); }).then(function () { h.toast('Signed out. Progress stays in this browser.'); }); }
        else if (a === 'back') { sentTo = ''; render(); }
      });
    }
    document.addEventListener('visibilitychange', function () {
      if (!user) return;
      if (document.visibilityState === 'visible') { if (!meta.dirty) pull(); }
      else if (meta.dirty) { clearTimeout(timer); push(); }
    });

    fetch('/api/config', { cache: 'no-store' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (cfg) {
        if (!cfg || !cfg.url || !cfg.anonKey) return;
        configured = true; render();
        return loadScript(SDK).then(function (sb) {
          client = sb.createClient(cfg.url, cfg.anonKey, {
            auth: { flowType: 'pkce', detectSessionInUrl: true, persistSession: true, autoRefreshToken: true, storageKey: 'mcg:sb-auth' }
          });
          render();
          client.auth.onAuthStateChange(function (ev, session) {
            // run outside the auth lock, as supabase-js recommends
            setTimeout(function () { setUser(session && session.user); }, 0);
          });
        }, function (e) { failed = (e && e.message) || 'the Supabase library did not load'; render(); });
      })
      .catch(function () { /* no cloud sync: browser storage only */ });
  }
  MCGSync.touch = function () {};
  window.MCGSync = MCGSync;
})();
