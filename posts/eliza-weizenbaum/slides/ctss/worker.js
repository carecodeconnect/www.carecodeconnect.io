// Runs CTSS on the emulated IBM 7094. Nothing typed leaves the browser.
importScripts('s709.js');
var q = [], out = '', live = false, last = 0, M;
var get = function (f) { return fetch(f).then(function (r) { if (!r.ok) throw Error(f + ' ' + r.status); return r; }); };
var disk = function (f) { return get(f + '.bin').then(function (r) { return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); }); };
var sleep = function (s) { return new Promise(function (r) { setTimeout(r, s * 1000); }); };
function send(s) { for (var i = 0; i < s.length; i++) q.push(s.charCodeAt(i)); q.push(13); }
function wait(p, t) { return new Promise(function (ok, no) { var end = Date.now() + t * 1000; (function f() {
  var i = out.indexOf(p); if (i >= 0) { out = out.slice(i + p.length); ok(); } else if (Date.now() > end) no(Error('No "' + p + '" from CTSS')); else setTimeout(f, 50); })(); }); }
M = { ttyOut: function (p, n) { var s = ''; for (var i = 0; i < n; i++) s += String.fromCharCode(M.HEAPU8[p + i] & 127); out = (out + s).slice(-4000); if (live) postMessage({ text: s }); },
  ttyIn: function () { if (!q.length) return -1; last = q.shift(); return last; }, ttyMore: function () { return q.length > 0 && last !== 13; }, ttyReady: function () { return q.length > 0; }, print: function () {}, printErr: function () {},
  locateFile: function (f) { return f; } };
onmessage = function (e) { if (!live) return; send(e.data); setTimeout(function () { if (live) send(''); }, 500); };
(async function () {
  try {
    postMessage({ status: 'Starting CTSS' });
    var names = ['DISK1', 'DISK2', 'DRUM1', 'DRUM2', 'DRUM3'], bufs = await Promise.all(names.map(disk));
    var cmd = new Uint8Array(await (await get('cmd.bin')).arrayBuffer()), run = await (await get('run.bin')).text();
    await S709(M); M.FS.mkdir('/d');
    names.forEach(function (n, i) { M.FS.writeFile('/d/' + n + '.BIN', new Uint8Array(bufs[i]), { canOwn: true }); }); bufs = null;
    M.FS.writeFile('/cmd.cbn', cmd); M.FS.writeFile('/run.cmd', run);
    M.callMain(['-C8', '-mCTSS', '-c/run.cmd', 'r=/cmd.cbn', 'p=/print', 'a3=/ctss.bcd', 'a9=/trace.bin', 'cd00=/d/DISK1.BIN', 'cn01=/d/DRUM1.BIN', 'cd42=/d/DISK2.BIN', 'ec32=7094', 'gh00=/d/DRUM2.BIN', 'gh01=/d/DRUM3.BIN']);
    await wait('READY', 120); await sleep(1); postMessage({ status: 'Logging in' });
    send('login eliza'); await wait('assword', 60); await sleep(1); send('eliza'); await wait('CTSS BEING USED', 60); await sleep(2);
    for (;;) { // when ELIZA ends, CTSS prints its ready line (R n.nnn+n.nnn): start ELIZA again
      live = true; out = ''; send('r eliza'); await wait('WISH TO PLAY', 90); await sleep(1); send('100'); await wait('INPUT', 90);
      out = ''; postMessage({ ready: true });
      while (!/\nR\s+\d*\.\d+\+\d*\.\d+/.test(out.replace(/\r/g, ''))) await sleep(.25);
      live = false; q.length = 0; postMessage({ restart: true }); await sleep(1);
    }
  } catch (err) { postMessage({ error: String(err) }); }
})();
