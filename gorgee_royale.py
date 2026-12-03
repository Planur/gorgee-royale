# Gorgée Royale — serveur minimal en Python 3 (aucune bibliothèque à installer)
# Version tout-en-un (la page du jeu est incluse). Lancer : python gorgee_royale.py  (ou ▶ dans Pydroid 3)   puis ouvrir l'adresse affichée sur chaque téléphone.
import json, os, random, socket, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PORT = int(os.environ.get('PORT', 8080))
PAGE = r'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#3b0764">
<title>Gorgée Royale</title>
<style>
:root{--ink:#2b0b3a;--cream:#fff4d6;--red:#ff2b4a;--yel:#ffd23f;--pink:#ff5fa2;--blue:#2ec4ff;--green:#3ddc84;--vio:#7b2ff7}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;min-height:100%}
body{font-family:"Trebuchet MS",system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);min-height:100vh;display:flex;flex-direction:column;align-items:center;padding:16px 14px 28px;overflow-x:hidden;
  background:radial-gradient(circle at 50% 30%,#8b3dff,#4a0a7a 55%,#22033b)}
/* fond : soleil de cirque qui tourne + confettis */
body::before{content:"";position:fixed;z-index:-1;left:50%;top:32%;width:240vmax;height:240vmax;margin:-120vmax 0 0 -120vmax;
  background:repeating-conic-gradient(#ffffff12 0 8deg,transparent 8deg 16deg);animation:spin 90s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.conf{position:fixed;top:-20px;width:9px;height:15px;z-index:-1;border-radius:2px;opacity:.9;animation:fall linear infinite}
@keyframes fall{to{transform:translateY(112vh) rotate(800deg)}}

.out{text-shadow:-2px -2px 0 var(--ink),2px -2px 0 var(--ink),-2px 2px 0 var(--ink),2px 2px 0 var(--ink)}
.title{font-family:"Arial Black","Segoe UI Black",system-ui,sans-serif;font-weight:900;font-size:2.6rem;line-height:1;text-align:center;margin:6px 0 0}
.title span{display:inline-block;color:var(--c);text-shadow:-2px -2px 0 var(--ink),2px -2px 0 var(--ink),-2px 2px 0 var(--ink),2px 2px 0 var(--ink),4px 5px 0 var(--ink);
  animation:hop 1.8s ease-in-out infinite;animation-delay:calc(var(--i) * .08s)}
@keyframes hop{0%,55%,100%{transform:none}25%{transform:translateY(-9px) rotate(-7deg)}}
.tag{color:#fff;font-weight:800;font-size:.85rem;margin:10px 0 14px;letter-spacing:.14em;text-transform:uppercase;text-shadow:2px 2px 0 var(--ink)}

.box{width:100%;max-width:420px}
input,button{font:inherit;border-radius:16px;padding:14px 16px}
input{width:100%;margin-bottom:14px;background:var(--cream);color:var(--ink);border:3px solid var(--ink);box-shadow:0 5px 0 var(--ink);font-size:1.1rem;font-weight:700;outline:none}
input::placeholder{color:#2b0b3a88}
.big{width:100%;font-family:"Arial Black","Segoe UI Black",system-ui,sans-serif;font-size:1.15rem;font-weight:900;letter-spacing:.03em;text-transform:uppercase;color:#fff;cursor:pointer;
  background:var(--red);border:3px solid var(--ink);box-shadow:0 6px 0 var(--ink);transition:transform .1s;
  text-shadow:-1.5px -1.5px 0 var(--ink),1.5px -1.5px 0 var(--ink),-1.5px 1.5px 0 var(--ink),1.5px 1.5px 0 var(--ink)}
.big:active{transform:translateY(4px);box-shadow:0 2px 0 var(--ink)}
.big.go{animation:boing 1.2s ease-in-out infinite}
@keyframes boing{0%,100%{transform:none}20%{transform:scale(1.05,.94)}40%{transform:scale(.97,1.05) translateY(-3px)}60%{transform:rotate(-1.5deg)}80%{transform:rotate(1.5deg)}}
.big:disabled{background:#eadcff;color:#5b3a78;text-shadow:none;animation:none;text-transform:none;font-family:inherit;font-weight:700;font-size:1rem;box-shadow:0 4px 0 #5b3a78;border-color:#5b3a78}

.players{display:flex;flex-wrap:wrap;gap:5px;margin:0 0 12px;justify-content:center;align-items:center}
.pl{padding:6px 11px;border-radius:999px;background:var(--cream);border:2px solid var(--ink);font-size:.9rem;font-weight:700;box-shadow:0 3px 0 var(--ink)}
.pl.now{background:var(--yel);font-weight:900;animation:bob 1s ease-in-out infinite}
@keyframes bob{0%,100%{transform:scale(1.08) rotate(-3deg)}50%{transform:scale(1.14) rotate(3deg)}}
.arr{color:#fff;font-weight:900;text-shadow:1px 1px 0 var(--ink)}

/* table de jeu : paquet + carte en 3D */
.table{display:flex;align-items:center;justify-content:center;gap:16px;margin:4px 0 18px}
.deck{position:relative;width:74px;height:104px;flex:none;cursor:pointer}
.deck .pile{position:absolute;inset:0;border-radius:12px;border:3px solid var(--ink);display:flex;align-items:center;justify-content:center;
  background:repeating-linear-gradient(90deg,var(--red) 0 9px,var(--cream) 9px 18px);box-shadow:var(--stack,none);transition:transform .15s}
.deck .pile span{background:var(--yel);border:3px solid var(--ink);border-radius:50%;width:46px;height:46px;display:flex;align-items:center;justify-content:center;font-size:1.6rem}
.deck.lift .pile{transform:translateY(-10px) rotate(-6deg) scale(1.06)}
.deck.ready .pile{animation:wiggle 1.4s ease-in-out infinite}
@keyframes wiggle{0%,70%,100%{transform:none}78%{transform:rotate(-6deg) translateY(-5px)}86%{transform:rotate(6deg) translateY(-5px)}94%{transform:rotate(-2deg)}}
.deck.shuffle .pile{animation:shuffle .7s ease-in-out}
@keyframes shuffle{25%{transform:translateX(-14px) rotate(-10deg)}50%{transform:translateX(14px) rotate(10deg)}75%{transform:translateX(-8px) rotate(-4deg)}}
.deck .n{position:absolute;bottom:-12px;right:-12px;background:var(--yel);color:var(--ink);font-weight:900;font-size:.85rem;border-radius:999px;padding:3px 8px;border:2px solid var(--ink)}
.slot{position:relative;width:176px;height:250px;perspective:1100px;flex:none}
.inner{position:absolute;inset:0;transform-style:preserve-3d;will-change:transform}
.inner.down{transform:rotateY(180deg)}
.face{position:absolute;inset:0;border-radius:18px;-webkit-backface-visibility:hidden;backface-visibility:hidden;border:4px solid var(--ink);box-shadow:6px 6px 0 var(--ink);overflow:hidden}
.front{background:var(--cream) radial-gradient(#2b0b3a1c 1.5px,transparent 2px) 0 0/13px 13px;display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:8px}
.front .art{width:100%;aspect-ratio:1;border:3px solid var(--ink);border-radius:12px;overflow:hidden;background:var(--c)}
.front .art svg{display:block;width:100%;height:100%}
.front .nm{background:var(--c);color:#fff;font-family:"Arial Black","Segoe UI Black",system-ui,sans-serif;font-weight:900;font-size:.95rem;text-transform:uppercase;text-align:center;line-height:1.1;
  padding:5px 10px;border:3px solid var(--ink);border-radius:10px;transform:rotate(-2deg);box-shadow:3px 3px 0 var(--ink);
  text-shadow:-1.5px -1.5px 0 var(--ink),1.5px -1.5px 0 var(--ink),-1.5px 1.5px 0 var(--ink),1.5px 1.5px 0 var(--ink)}
.front .st{font-size:.65rem;letter-spacing:.4em;font-weight:900;color:var(--ink)}
.cb{background:repeating-conic-gradient(from 0deg at 50% 45%,var(--red) 0 12deg,var(--cream) 12deg 24deg);display:flex;align-items:center;justify-content:center}
.cb svg{width:90%}
.back{transform:rotateY(180deg)}
.jcard{width:150px;height:212px;margin:6px auto 22px;border:4px solid var(--ink);border-radius:18px;box-shadow:6px 6px 0 var(--ink);animation:sway 2.4s ease-in-out infinite}
@keyframes sway{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg) translateY(-8px)}}
.rays,.whirl{transform-box:fill-box;transform-origin:center;animation:spin 24s linear infinite}
.whirl{animation-duration:3s}
.ghost{position:fixed;z-index:8;pointer-events:none}
.shock{position:absolute;inset:-10px;border-radius:24px;border:5px solid var(--yel);pointer-events:none;opacity:0}
.shock.go{animation:shock .7s ease-out}
@keyframes shock{from{opacity:.95;transform:scale(.8)}to{opacity:0;transform:scale(1.6)}}

.rule{text-align:center;min-height:5em;padding:12px 14px;margin-bottom:14px;border-radius:18px;background:var(--cream);border:3px solid var(--ink);box-shadow:0 6px 0 var(--ink)}
.rule.in{animation:ruleIn .45s cubic-bezier(.2,1.3,.4,1) both}
@keyframes ruleIn{from{opacity:0;transform:translateY(18px) scale(.95) rotate(-2deg)}}
.rule b{display:block;font-family:"Arial Black","Segoe UI Black",system-ui,sans-serif;font-size:1.35rem;font-weight:900;margin-bottom:6px;text-transform:uppercase;color:var(--c,var(--red));
  text-shadow:-1.5px -1.5px 0 var(--ink),1.5px -1.5px 0 var(--ink),-1.5px 1.5px 0 var(--ink),1.5px 1.5px 0 var(--ink),2px 3px 0 var(--ink)}
.rule span{font-size:1.05rem;line-height:1.4;font-weight:600}
.rule .who{color:var(--red);font-weight:900}
.rule small{display:block;margin-top:6px;font-size:.88rem;line-height:1.35;opacity:.85}

.mini{margin:0 0 14px;text-align:center}
.mini:empty{display:none}
.panel{background:#fff;border:3px solid var(--ink);border-radius:18px;padding:12px;box-shadow:0 5px 0 var(--ink);font-weight:700;line-height:1.4}
.chips{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:8px 0 4px}
.chip{background:var(--yel);color:var(--ink);font-weight:900;padding:10px 14px;border:3px solid var(--ink);box-shadow:0 4px 0 var(--ink);cursor:pointer;border-radius:14px}
.chip:active,.chip.on{transform:translateY(2px);box-shadow:0 2px 0 var(--ink)}
.chip.on{background:var(--green)}
.chip.sm{padding:9px 9px;min-width:50px}
.chip.hot{background:var(--red);color:#fff;text-shadow:1px 1px 0 var(--ink)}
.secret{background:var(--ink);color:var(--yel);border-radius:14px;padding:12px;font-size:1.15rem;font-weight:900;cursor:pointer;margin-top:8px}
.secret i{font-style:normal;filter:blur(9px);transition:filter .2s}
.secret.open i{filter:none}
.secret small{color:#fff;font-size:.75rem;font-weight:600;opacity:.8}
.coin{width:76px;height:76px;margin:4px auto 8px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#fff3a0,#f5b700 60%,#c98a00);border:4px solid var(--ink);display:flex;align-items:center;justify-content:center;font-size:2rem}
.coin.spin{animation:coin 1.3s cubic-bezier(.2,.7,.3,1)}
@keyframes coin{from{transform:translateY(-40px) rotateY(0)}55%{transform:translateY(-80px) rotateY(1200deg)}to{transform:rotateY(1800deg)}}
.late{animation:late .4s 1.3s both}
@keyframes late{from{opacity:0;transform:scale(.6)}}
.spinname{display:block;font-family:"Arial Black","Segoe UI Black",system-ui,sans-serif;font-size:1.6rem;font-weight:900;color:var(--red);margin:4px 0;text-transform:uppercase}
.spinname.hit{animation:pop .5s cubic-bezier(.2,1.6,.4,1)}

/* malus : badges sur les prénoms, fiche d'un joueur, « Tes malus » */
.pl{cursor:pointer}
.pl i{font-style:normal;margin-left:4px;letter-spacing:-2px}
.mine{margin:0 0 14px;text-align:left}
.mine>b{display:block;text-align:center;margin-bottom:6px;font-family:"Arial Black","Segoe UI Black",system-ui,sans-serif;font-size:1rem;text-transform:uppercase}
.mal{display:flex;gap:10px;align-items:flex-start;padding:8px 10px;margin-top:6px;border-radius:12px;border:2px solid var(--ink);background:var(--cream);font-weight:600;font-size:.92rem;line-height:1.35;text-align:left}
.mal .ic{font-size:1.5rem;line-height:1;flex:none;width:34px;height:34px;border-radius:50%;background:var(--c);border:2px solid var(--ink);display:flex;align-items:center;justify-content:center}
.mal b{font-weight:900}
.mal .tl{display:inline-block;background:var(--ink);color:var(--yel);border-radius:999px;padding:1px 8px;font-size:.75rem;font-weight:800;margin-left:4px}
.spoil{filter:blur(6px);cursor:pointer;transition:filter .2s}
.spoil.open{filter:none}
.none{text-align:center;opacity:.7;font-weight:600;margin-top:6px}
.sheet{position:fixed;inset:0;z-index:20;background:#22033bcc;display:flex;align-items:flex-end;justify-content:center;padding:12px}
.sheet .panel{width:100%;max-width:420px;max-height:80vh;overflow:auto;position:relative;animation:ruleIn .3s cubic-bezier(.2,1.3,.4,1)}
.sheet h3{margin:0 30px 4px;text-align:center;font-family:"Arial Black","Segoe UI Black",system-ui,sans-serif;text-transform:uppercase}
.sheet .x{position:absolute;top:6px;right:6px;background:var(--cream);border:2px solid var(--ink);border-radius:50%;width:34px;height:34px;padding:0;font-weight:900;cursor:pointer}
.pick2{margin-top:6px}
.tin{display:flex;gap:6px;margin-top:8px}
.tin input{margin:0;padding:10px 12px;font-size:1rem;box-shadow:0 3px 0 var(--ink)}
.tin .chip{flex:none}
.info{text-align:center;font-size:.9rem;color:#fff;font-weight:700;margin:10px 0;text-shadow:1px 1px 0 var(--ink)}
.row{display:flex;gap:8px;justify-content:center;margin-top:16px;flex-wrap:wrap}
.sec{background:var(--cream);color:var(--ink);border:2px solid var(--ink);box-shadow:0 3px 0 var(--ink);padding:8px 12px;font-size:.85rem;font-weight:700;cursor:pointer}
.hide{display:none!important}

/* salon d'attente */
.invite{text-align:center;font-size:.95rem;font-weight:700;line-height:1.5;padding:12px;border-radius:16px;border:3px dashed var(--ink);background:var(--yel);margin-bottom:16px}
.invite b{font-size:1.15rem;color:var(--red);word-break:break-all}
.share{display:block;margin:10px auto 0;background:var(--green);color:var(--ink);font-weight:900;padding:10px 16px;cursor:pointer;border:3px solid var(--ink);box-shadow:0 4px 0 var(--ink)}
.lob{text-align:center;font-family:"Arial Black","Segoe UI Black",system-ui,sans-serif;color:#fff;font-size:1.25rem;font-weight:900;margin:0 0 12px;text-transform:uppercase}
.lobby{list-style:none;padding:0;margin:0 0 18px;display:flex;flex-direction:column;gap:8px}
.lobby li{display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:16px;background:var(--cream);border:3px solid var(--ink);box-shadow:0 4px 0 var(--ink);font-size:1.1rem;font-weight:800}
.lobby li:nth-child(odd){transform:rotate(-1deg)}.lobby li:nth-child(even){transform:rotate(1deg)}
.lobby li.pop{animation:pop .5s cubic-bezier(.2,1.6,.4,1)}
@keyframes pop{from{transform:scale(.4) translateY(20px);opacity:0}}
.lobby .av{width:38px;height:38px;border-radius:50%;background:var(--c);border:3px solid var(--ink);color:var(--ink);display:flex;align-items:center;justify-content:center;font-weight:900;flex:none}
.lobby .nm{flex:1}
.lobby .x{background:transparent;color:var(--ink);opacity:.6;padding:4px 8px;font-size:1rem;cursor:pointer;border:0}
.lobby .you{font-size:.8rem;color:var(--red)}

/* petites bulles qui s'envolent à chaque pioche */
.fx{position:fixed;pointer-events:none;font-size:1.8rem;z-index:9;animation:up 1.3s ease-out forwards}
@keyframes up{to{transform:translate(var(--dx),-60vh) rotate(var(--r));opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.conf{display:none}}
</style>
</head>
<body>
<div class="title" id="title">GORGÉE ROYALE</div>
<div class="tag">🤡 pioche · trinque · délire 🍾</div>

<div id="join" class="box hide">
  <div class="jcard cb" id="joinCard"></div>
  <input id="name" placeholder="Ton prénom" maxlength="16" autocomplete="off">
  <button class="big go" id="joinBtn">🎪 Entrer sous le chapiteau</button>
  <p class="info" id="already">Tous les joueurs ouvrent la même adresse.</p>
</div>

<div id="lobby" class="box hide">
  <div class="invite">📲 Invite tes potes, ils ouvrent :<br><b id="addr"></b>
    <button class="share hide" id="shareBtn">📤 Envoyer le lien</button></div>
  <h2 class="lob">🎪 Le chapiteau · <span id="count"></span></h2>
  <ul id="lobbyList" class="lobby"></ul>
  <button class="big" id="startBtn">Lancer le spectacle</button>
  <p class="info" id="lobbyInfo"></p>
  <div class="row"><button class="sec" id="leaveBtn2">Quitter</button></div>
</div>

<div id="game" class="box hide">
  <div id="players" class="players"></div>
  <div class="table">
    <div id="deck" class="deck"><div class="pile"><span>🤡</span></div><span id="deckN" class="n"></span></div>
    <div id="slot" class="slot">
      <div id="inner" class="inner down">
        <div id="front" class="face front"></div>
        <div id="backFace" class="face back cb"></div>
      </div>
      <div id="shock" class="shock"></div>
    </div>
  </div>
  <div id="rule" class="rule"></div>
  <div id="mini" class="mini"></div>
  <div id="mine" class="panel mine"></div>
  <button class="big" id="drawBtn">Piocher</button>
  <p id="info" class="info"></p>
  <div class="row">
    <button class="sec" id="skipBtn">Passer le tour</button>
    <button class="sec" id="resetBtn">Nouvelle partie</button>
    <button class="sec" id="leaveBtn">Quitter</button>
  </div>
</div>

<p id="offline" class="info hide">Connexion perdue, reconnexion…</p>
<div id="sheet" class="sheet hide"><div class="panel"><button class="x" id="sheetX">✕</button><h3 id="shT"></h3><div id="shL"></div></div></div>

<script>
const $ = id => document.getElementById(id);
let me = localStorage.getItem('pid');
let S = null, lastDraw = null, wasMyTurn = false, prevLeft = null, busy = false;
let SEC = {}, askedSec = null, secOpen = false, picked = [], stake = 2, lastMini = null, lastGame = null;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- Dessins (SVG fait main, quasi rien à télécharger) ---------- */
const INK = '#2b0b3a';
const SW = `stroke="${INK}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"`;
const f1 = n => Math.round(n * 10) / 10;
const emo = (e, x, y, s, r = 0) => `<text x="${x}" y="${y}" font-size="${s}" text-anchor="middle" dominant-baseline="central"${r ? ` transform="rotate(${r} ${x} ${y})"` : ''}>${e}</text>`;
const spark = (x, y, r, c = '#fff') => `<path d="M${x} ${y - r}Q${x} ${y} ${x + r} ${y}Q${x} ${y} ${x} ${y + r}Q${x} ${y} ${x - r} ${y}Q${x} ${y} ${x} ${y - r}Z" fill="${c}"/>`;

function rays(c1, c2) {
  let p = '';
  for (let i = 0; i < 16; i++) {
    const a = i * Math.PI / 8, b = a + Math.PI / 16;
    p += `M100 100L${f1(100 + 170 * Math.cos(a))} ${f1(100 + 170 * Math.sin(a))}L${f1(100 + 170 * Math.cos(b))} ${f1(100 + 170 * Math.sin(b))}Z`;
  }
  return `<rect width="200" height="200" fill="${c1}"/><path class="rays" d="${p}" fill="${c2}"/>`;
}

function bubble(x, y, t, w, fs = 15, tail = true) {
  return `<g>${tail ? `<path d="M${x - 8} ${y + 12}l-10 16 22-12z" fill="#fff" ${SW}/>` : ''}<rect x="${x - w / 2}" y="${y - 16}" width="${w}" height="32" rx="16" fill="#fff" ${SW}/>` +
    `<text x="${x}" y="${y + 1}" font-size="${fs}" font-weight="900" text-anchor="middle" dominant-baseline="central" fill="${INK}" font-family="Arial Black,system-ui,sans-serif">${t}</text></g>`;
}

// Bouteille : x, y, rotation, couleur ; o.k = taille, o.pop = bouchon qui saute, o.lab = étiquette
function bottle(x, y, r, col, o = {}) {
  const top = o.pop
    ? `<circle cx="-6" cy="-50" r="7" fill="#fff"/><circle cx="5" cy="-55" r="8" fill="#fff"/><circle cx="-1" cy="-64" r="6" fill="#fff"/><rect x="-5" y="-94" width="10" height="13" rx="3" fill="#c98a52" transform="rotate(25 0 -88)"/>`
    : `<rect x="-8" y="-50" width="16" height="9" rx="2" fill="${o.cap || '#ffd23f'}"/>`;
  return `<g transform="translate(${x} ${y}) rotate(${r}) scale(${o.k || 1})" ${SW}><rect x="-6" y="-44" width="12" height="20" fill="${col}"/>${top}` +
    `<path d="M-6 -26C-6 -18 -17 -17 -17 -6V30Q-17 37 -10 37H10Q17 37 17 30V-6C17 -17 6 -18 6 -26Z" fill="${col}"/>` +
    `<rect x="-12" y="1" width="24" height="18" rx="3" fill="#fff4d6"/>` +
    `<text x="0" y="10.5" font-size="9" font-weight="900" text-anchor="middle" dominant-baseline="central" fill="${INK}" stroke="none">${o.lab || 'XXX'}</text>` +
    `<path d="M-13 -4V26" stroke="#fff" stroke-opacity=".55"/></g>`;
}

function wheel(x, y, r) {
  const cols = ['#ffd23f', '#fff4d6', '#2ec4ff', '#fff4d6', '#3ddc84', '#fff4d6', '#ff5fa2', '#fff4d6'];
  let s = '';
  for (let i = 0; i < 8; i++) {
    const a = i * Math.PI / 4, b = a + Math.PI / 4;
    s += `<path d="M0 0L${f1(r * Math.cos(a))} ${f1(r * Math.sin(a))}A${r} ${r} 0 0 1 ${f1(r * Math.cos(b))} ${f1(r * Math.sin(b))}Z" fill="${cols[i]}" ${SW}/>`;
  }
  return `<g transform="translate(${x} ${y})"><g class="whirl">${s}</g><circle r="6" fill="#ff2b4a" ${SW}/><path d="M0 ${-r + 4}l-8-16h16z" fill="#ff2b4a" ${SW}/></g>`;
}

function star(x, y, r, c) {
  let d = '';
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + i * Math.PI / 5, k = i % 2 ? r * .45 : r;
    d += (i ? 'L' : 'M') + f1(x + k * Math.cos(a)) + ' ' + f1(y + k * Math.sin(a));
  }
  return `<path d="${d}Z" fill="${c}" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round"/>`;
}

const EYE = (x, dx = 1) => `<circle cx="${x}" cy="100" r="7" fill="#fff" ${SW}/><circle cx="${x + dx}" cy="101" r="3.5" fill="${INK}"/>`;
const LINE = `fill="none" stroke="${INK}" stroke-width="4" stroke-linecap="round"`;
const EYES = {
  none: '',
  happy: `<path d="M75 102q9-12 18 0M107 102q9-12 18 0" ${LINE}/>`,
  open: `<path d="M84 82l7 18-7 18-7-18zM116 82l7 18-7 18-7-18z" fill="#2ec4ff" ${SW}/>` + EYE(84) + EYE(116),
  side: `<ellipse cx="84" cy="100" rx="9" ry="8" fill="#fff" ${SW}/><ellipse cx="116" cy="100" rx="9" ry="8" fill="#fff" ${SW}/><circle cx="90" cy="100" r="3.5" fill="${INK}"/><circle cx="122" cy="100" r="3.5" fill="${INK}"/><path d="M74 88q10-4 20 0M106 88q10-4 20 0" ${LINE}/>`,
  googly: `<circle cx="83" cy="98" r="11" fill="#fff" ${SW}/><circle cx="118" cy="100" r="9" fill="#fff" ${SW}/><circle cx="87" cy="93" r="4.5" fill="${INK}"/><circle cx="114" cy="105" r="4" fill="${INK}"/>`,
  stars: star(84, 100, 12, '#ffd23f') + star(116, 100, 12, '#ffd23f'),
  angry: EYE(84, 2) + EYE(116, -2) + `<path d="M72 86l20 8M128 86l-20 8" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`,
  sly: `<path d="M75 100h18M107 100h18" ${LINE}/><path d="M78 100a6 5 0 0 0 12 0zM110 100a6 5 0 0 0 12 0z" fill="${INK}"/><path d="M106 88q10-7 20 0" ${LINE}/>`,
  sleepy: `<path d="M75 100q9 7 18 0M107 100q9 7 18 0" ${LINE}/>`,
  x: `<path d="M78 94l12 12M90 94l-12 12M110 94l12 12M122 94l-12 12" ${LINE}/>`,
  wink: `<path d="M75 102q9-12 18 0" ${LINE}/>` + EYE(116) + `<path d="M110 90l-3-5M116 89v-6M122 90l3-5" ${LINE} stroke-width="3"/>`,
};
let teeth = 'M74 131';
for (let i = 1; i <= 12; i++) teeth += `L${f1(74 + i * 52 / 12)} ${i % 2 ? 138 : 131}`;
const MOUTH = {
  none: '',
  grin: `<path d="M74 130q26 30 52 0q-26 8-52 0z" fill="#ff2b4a" ${SW}/><path d="M81 133q19 17 38 0q-19 6-38 0z" fill="#5a0b25"/>`,
  laugh: `<path d="M72 128H128Q126 160 100 160Q74 160 72 128Z" fill="#5a0b25" ${SW}/><path d="M75 129.5H125V135H75Z" fill="#fff"/><path d="M88 153Q100 143 112 153Q100 159 88 153Z" fill="#ff8fb3"/>`,
  smirk: `<path d="M82 138q16 10 34-6" ${LINE}/>`,
  o: `<ellipse cx="100" cy="143" rx="8" ry="10" fill="#5a0b25" ${SW}/>`,
  evil: `<path d="M72 130Q100 162 128 130Z" fill="#5a0b25" ${SW}/><path d="${teeth}Z" fill="#fff"/>`,
  zip: `<path d="M80 138h40" ${LINE}/><path d="M84 133v10M92 133v10M100 133v10M108 133v10M116 133v10" stroke="${INK}" stroke-width="2"/><rect x="119" y="134" width="8" height="12" rx="2" fill="#ffd23f" ${SW}/>`,
  tongue: `<path d="M80 134q20 14 40 0" ${LINE}/><path d="M93 140Q93 157 101 157Q109 157 109 140Z" fill="#ff8fb3" ${SW}/>`,
  wavy: `<path d="M76 138q6-7 12 0t12 0 12 0 12 0" ${LINE}/>`,
};
const ACC = {
  shades: () => `<path d="M66 97h68" ${LINE}/><rect x="70" y="91" width="27" height="17" rx="6" fill="${INK}"/><rect x="103" y="91" width="27" height="17" rx="6" fill="${INK}"/><path d="M76 96h7M109 96h7" stroke="#fff" stroke-width="3" stroke-linecap="round"/>`,
  mask: o => `<path d="M64 96Q82 82 100 94Q118 82 136 96Q134 114 116 112Q104 110 100 104Q96 110 84 112Q66 114 64 96Z" fill="${o.maskc || INK}" ${SW}/><circle cx="84" cy="99" r="5.5" fill="#fff"/><circle cx="116" cy="99" r="5.5" fill="#fff"/><circle cx="85.5" cy="100" r="2.8" fill="${INK}"/><circle cx="117.5" cy="100" r="2.8" fill="${INK}"/>`,
  groucho: () => `<path d="M72 85q12-8 24 0M104 85q12-8 24 0" ${LINE} stroke-width="6"/><circle cx="84" cy="100" r="11" fill="#fff" ${SW}/><circle cx="116" cy="100" r="11" fill="#fff" ${SW}/><path d="M95 100h10" ${LINE} stroke-width="3"/><circle cx="87" cy="101" r="4" fill="${INK}"/><circle cx="119" cy="101" r="4" fill="${INK}"/><path d="M72 133Q86 119 100 127Q114 119 128 133Q114 139 100 132Q86 139 72 133Z" fill="${INK}"/>`,
  sweat: () => `<path d="M140 78q8 12 0 17q-8-5 0-17z" fill="#2ec4ff" ${SW}/>`,
  zzz: () => `<text x="150" y="60" font-size="24" font-weight="900" fill="#fff" stroke="${INK}" stroke-width="2" font-family="Arial Black,system-ui">Z</text><text x="170" y="38" font-size="16" font-weight="900" fill="#fff" stroke="${INK}" stroke-width="2" font-family="Arial Black,system-ui">z</text>`,
};
const HATS = {
  none: () => '',
  cone: (c = '#2ec4ff') => `<path d="M72 74L108 6L130 72Z" fill="${c}" ${SW}/><circle cx="96" cy="54" r="4.5" fill="#fff"/><circle cx="112" cy="36" r="4" fill="#fff"/><circle cx="114" cy="60" r="4" fill="#fff"/><circle cx="108" cy="7" r="8" fill="#ffd23f" ${SW}/>`,
  jester: (c = '#7b2ff7') => `<path d="M62 82Q56 50 28 44Q58 34 80 52Q86 18 100 4Q114 18 120 52Q142 34 172 44Q144 50 138 82Z" fill="${c}" ${SW}/><path d="M80 52Q86 18 100 4Q114 18 120 52Q100 60 80 52Z" fill="#3ddc84" ${SW}/><path d="M58 84Q100 66 142 84L140 94Q100 78 60 94Z" fill="#ffd23f" ${SW}/><circle cx="28" cy="44" r="7" fill="#ffd23f" ${SW}/><circle cx="100" cy="6" r="7" fill="#ffd23f" ${SW}/><circle cx="172" cy="44" r="7" fill="#ffd23f" ${SW}/>`,
  crown: () => `<path d="M64 76L60 36L82 54L100 24L118 54L140 36L136 76Z" fill="#ffd23f" ${SW}/><circle cx="100" cy="62" r="6" fill="#ff2b4a" ${SW}/><circle cx="79" cy="66" r="4" fill="#2ec4ff"/><circle cx="121" cy="66" r="4" fill="#2ec4ff"/><circle cx="60" cy="34" r="5" fill="#ffd23f" ${SW}/><circle cx="100" cy="22" r="5" fill="#ffd23f" ${SW}/><circle cx="140" cy="34" r="5" fill="#ffd23f" ${SW}/>`,
  tiara: () => `<path d="M70 74Q100 54 130 74L124 56L112 62L100 38L88 62L76 56Z" fill="#ffd23f" ${SW}/><path d="M100 52c-4-5-10-1-6 4l6 6 6-6c4-5-2-9-6-4z" fill="#ff2b4a"/>`,
  top: () => `<g transform="rotate(-8 100 66)"><rect x="72" y="12" width="56" height="54" rx="4" fill="#1d0f2b" ${SW}/><rect x="73.5" y="46" width="53" height="10" fill="#ff2b4a"/><rect x="58" y="62" width="84" height="11" rx="5" fill="#1d0f2b" ${SW}/></g>`,
  witch: () => `<path d="M72 74Q86 44 92 8Q106 30 140 30Q118 42 128 74Z" fill="#4b1a7a" ${SW}/><path d="M76 64Q102 58 127 64V73Q102 67 76 73Z" fill="#3ddc84"/><ellipse cx="100" cy="76" rx="52" ry="9" fill="#4b1a7a" ${SW}/>`,
  horns: () => `<path d="M72 78Q54 54 62 28Q72 54 90 68ZM128 78Q146 54 138 28Q128 54 110 68Z" fill="#ff2b4a" ${SW}/>`,
  beret: () => `<path d="M106 50v-10" ${LINE}/><ellipse cx="102" cy="64" rx="44" ry="15" fill="#1d0f2b" ${SW} transform="rotate(-10 102 64)"/>`,
  fedora: () => `<path d="M70 72Q68 36 100 34Q132 36 130 72Z" fill="#5b3a29" ${SW}/><path d="M70 62Q100 56 130 62V71Q100 65 70 71Z" fill="${INK}"/><ellipse cx="100" cy="74" rx="56" ry="10" fill="#5b3a29" ${SW}/>`,
  moai: () => emo('🗿', 100, 38, 58),
};

// Tête de clown : o.hair, o.eyes, o.mouth, o.hat (+ o.hatc), o.acc, o.face, o.blush, position x/y, rotation rot, taille k
function clown(o = {}) {
  const hair = o.hair || '#ff5fa2', bl = o.blush ? 10 : 7;
  let s = '';
  if (hair !== 'none') s += `<g fill="${hair}" ${SW}>` + [[56, 96, 20], [50, 124, 17], [144, 96, 20], [150, 124, 17], [68, 74, 16], [132, 74, 16]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}"/>`).join('') + '</g>';
  s += `<circle cx="100" cy="110" r="44" fill="${o.face || '#fff6ea'}" ${SW}/>`;
  s += EYES[o.eyes || 'happy'];
  s += `<circle cx="76" cy="124" r="${bl}" fill="#ff5fa2" opacity=".6"/><circle cx="124" cy="124" r="${bl}" fill="#ff5fa2" opacity=".6"/>`;
  s += MOUTH[o.mouth || 'grin'];
  if (o.acc) s += ACC[o.acc](o);
  s += `<circle cx="100" cy="117" r="10" fill="#ff2b4a" ${SW}/><circle cx="96.5" cy="113.5" r="3" fill="#fff"/>`;
  if (o.hat) s += HATS[o.hat](o.hatc);
  return `<g transform="translate(${o.x || 100} ${o.y || 110}) rotate(${o.rot || 0}) scale(${o.k || 1}) translate(-100 -110)">${s}</g>`;
}

/* ---------- Les cartes : nom, couleur, règle (t), détail (m) et dessin (a) ---------- */
const ROLES = {
  bouffon: { n: 'Le Bouffon', c: '#7b2ff7', r: '#9d6bff',
    t: "Impose un accent à tout le monde pendant 1 tour. Qui l'oublie boit 1 gorgée.",
    a: () => clown({ hat: 'jester', eyes: 'open', mouth: 'laugh' }) + bottle(166, 170, 22, '#3ddc84') + bubble(40, 30, '¡Olé!', 66) },
  voleur: { n: 'Le Voleur', c: '#14b8a6', r: '#43d6c4',
    t: 'Choisis un joueur : il te donne 1 gorgée de son verre ou boit 1 gorgée (son choix).',
    a: () => clown({ hat: 'beret', acc: 'mask', eyes: 'none', mouth: 'smirk', hair: '#ffd23f' }) + bottle(34, 168, -28, '#ff2b4a') + emo('💰', 166, 166, 40) },
  reine: { n: 'La Reine', c: '#ff5fa2', r: '#ff8cc0',
    t: "Lie deux joueurs pendant 2 tours : quand l'un boit, l'autre boit aussi.",
    a: () => clown({ hat: 'tiara', eyes: 'wink', mouth: 'grin', hair: '#ffd23f' }) + `<path d="M36 176Q100 214 164 176" fill="none" stroke="${INK}" stroke-width="4" stroke-dasharray="7 6"/>` +
      bottle(30, 166, -15, '#7b2ff7') + bottle(170, 166, 15, '#2ec4ff') + emo('💞', 100, 182, 30) },
  sorciere: { n: 'La Sorcière', c: '#3ddc84', r: '#7df0ae',
    t: 'Choisis un joueur : pendant 1 tour, il ne dit plus « je », « oui », « non » ni aucun pronom. Erreur = 1 gorgée.',
    a: () => clown({ hat: 'witch', eyes: 'sly', mouth: 'evil', hair: '#ff8c1a', face: '#e6ffd9' }) + bottle(166, 168, 18, '#7b2ff7', { lab: '☠' }) + emo('🔮', 34, 170, 36) + bubble(38, 28, '🚫 JE', 64, 14) },
  roi: { n: 'Le Roi juste', c: '#ffb703', r: '#ffd23f',
    t: "Crée une règle pour 3 tours (ex. pas de prénoms). Qui l'enfreint boit 1 gorgée.",
    a: () => clown({ hat: 'crown', eyes: 'happy', mouth: 'grin', hair: '#ff2b4a' }) + emo('📜', 166, 166, 40, -15) + bottle(34, 168, -20, '#2ec4ff') },
  tyran: { n: 'Le Tyran', c: '#ff2b4a', r: '#ff6b81',
    t: "Impose un gage à un joueur. S'il refuse, il boit 2 gorgées.",
    a: () => clown({ hat: 'horns', eyes: 'angry', mouth: 'evil', hair: '#1d0f2b' }) + emo('🔱', 170, 150, 46, 20) + emo('🔥', 30, 170, 34) + emo('🔥', 56, 186, 24) },
  heros: { n: 'Le Héros', c: '#2ec4ff', r: '#7fdcff',
    t: 'Tout le monde boit 1 gorgée, sauf toi.',
    a: () => clown({ acc: 'mask', maskc: '#ffd23f', eyes: 'none', mouth: 'grin', hair: '#ff2b4a' }) + emo('🏆', 166, 164, 42) +
      bottle(28, 172, -12, '#3ddc84', { k: .7 }) + bottle(52, 184, 8, '#ff5fa2', { k: .6 }) + spark(168, 40, 12) + spark(32, 46, 9) + spark(150, 18, 6) },
  duel: { n: 'Le Duel', c: '#ff8c1a', r: '#ffb057',
    t: 'Défie un joueur à pierre-feuille-ciseaux. Le perdant boit 3 gorgées.',
    a: () => bottle(100, 150, -40, '#7b2ff7', { k: 1.4 }) + bottle(100, 150, 40, '#3ddc84', { k: 1.4 }) + clown({ eyes: 'angry', mouth: 'o', hat: 'cone', hatc: '#ff2b4a' }) +
      emo('✊', 34, 178, 28) + emo('✌️', 166, 178, 28) },
  totem: { n: 'Le Totem', c: '#b45309', r: '#d97706',
    t: "Donne le totem à un joueur : pendant 2 tours, il boit une petite gorgée dès qu'un autre boit.",
    a: () => clown({ hat: 'moai', eyes: 'x', mouth: 'wavy', hair: '#3ddc84' }) + bottle(32, 168, -20, '#ff2b4a') + bottle(168, 168, 20, '#ffd23f', { cap: '#ff2b4a' }) },
  espion: { n: 'Le Clown espion', c: '#475569', r: '#64748b',
    t: 'Place ton mot secret dans la conversation avant ton prochain tour.',
    m: 'Personne ne le grille : distribue 4 · Grillé (« ESPION ! » + le bon mot) : bois 3 · Fausse accusation : l’accusateur boit 2.',
    a: () => clown({ hat: 'fedora', acc: 'shades', eyes: 'none', mouth: 'smirk', hair: '#ff8c1a' }) + emo('🔍', 166, 164, 42, -10) + bottle(34, 172, -15, '#1d0f2b', { cap: '#ff2b4a' }) + bubble(38, 26, 'chut…', 62, 14) },
  imitateur: { n: "L'Imitateur", c: '#d946ef', r: '#e879f9',
    t: 'Imite en secret le joueur affiché sur ton téléphone. Le premier qui devine distribue 2.',
    m: 'Personne ne trouve en 30 s : tu bois 2 · La victime boit 1 dans tous les cas.',
    a: () => clown({ hat: 'top', acc: 'groucho', eyes: 'none', mouth: 'o', hair: '#2ec4ff' }) + emo('🎭', 168, 164, 40) + bottle(32, 170, -18, '#ffd23f') },
  mouchard: { n: 'Le Mouchard', c: '#65a30d', r: '#84cc16',
    t: 'Ta cible secrète a un mot interdit qu’elle ignore. Dès qu’elle le dit : « MOUCHARD ! », elle boit 1.',
    m: 'Mission de 2 tours, ou jusqu’à ce qu’elle trouve le mot.',
    a: () => clown({ hat: 'cone', hatc: '#ff5fa2', eyes: 'side', mouth: 'o', hair: '#7b2ff7' }) + emo('👂', 174, 104, 34) + bottle(28, 158, -20, '#ff2b4a', { k: .8 }) + bubble(100, 182, 'MOUCHARD !', 118, 14, false) },
  pile: { n: 'Pile ou Fesse', c: '#f59e0b', r: '#fbbf24',
    t: 'Mise de 1 à 5 gorgées et choisis pile ou fesse.',
    m: 'Gagné : distribue le double · Perdu : bois ta mise.',
    a: () => clown({ hat: 'top', eyes: 'stars', mouth: 'laugh', hair: '#ff5fa2' }) +
      `<path d="M132 134l-12-6M134 148l-14-1" stroke="#fff" stroke-width="4" stroke-linecap="round"/><g transform="translate(162 158) rotate(-12)"><circle r="25" fill="#ffd23f" ${SW}/><circle r="18" fill="none" stroke="#c98a00" stroke-width="3"/>${emo('🍑', 0, 1, 22)}</g>` +
      bottle(34, 170, -18, '#7b2ff7') },
  roue: { n: 'La Roue du Cirque', c: '#e11d48', r: '#fb7185',
    t: 'La roue désigne un joueur et un nombre de gorgées. Il boit… ou relance à ses risques.',
    m: 'Relance : si ça tombe sur un autre, il boit le double ; si ça retombe sur lui, le triple.',
    a: () => clown({ hat: 'cone', hatc: '#ffd23f', eyes: 'googly', mouth: 'laugh', hair: '#2ec4ff' }) + wheel(160, 160, 32) + bottle(30, 170, -18, '#3ddc84') },
  ralenti: { n: 'Le Ralenti', c: '#06b6d4', r: '#67e8f9',
    t: 'Pendant un tour complet, tu réagis à tout avec 3 secondes de retard, rires compris.',
    m: 'Chaque réaction immédiate : 1 gorgée.',
    a: () => clown({ eyes: 'sleepy', mouth: 'wavy', acc: 'zzz', hair: '#ff8c1a' }) + emo('🐌', 40, 172, 40) + bottle(168, 172, 30, '#ff2b4a') },
  mime: { n: 'Le Mime', c: '#1d0f2b', r: '#f1f5f9', tc: '#ffffff',
    t: 'Choisis un joueur : pendant 1 tour, il copie tous tes gestes. Chaque oubli : 1 gorgée.',
    a: () => clown({ hat: 'beret', eyes: 'open', mouth: 'zip', hair: 'none', face: '#ffffff' }) + emo('👐', 100, 182, 34) + bottle(168, 168, 20, '#ff2b4a', { k: .8 }) + bottle(32, 168, -20, '#2ec4ff', { k: .8 }) },
  texto: { n: 'Le Texto gênant', c: '#ec4899', r: '#f9a8d4',
    t: 'Ton voisin de gauche choisit une de tes 10 dernières conversations : envoie « tu me manques 🥺 »… ou bois 4.',
    a: () => clown({ hat: 'cone', hatc: '#2ec4ff', eyes: 'happy', mouth: 'o', acc: 'sweat', blush: true, hair: '#ffd23f' }) +
      `<g transform="translate(160 158) rotate(14)" ${SW}><rect x="-22" y="-36" width="44" height="72" rx="8" fill="#1d0f2b"/><rect x="-17" y="-29" width="34" height="54" rx="4" fill="#bfe9ff" stroke="none"/><rect x="-14" y="-24" width="28" height="20" rx="8" fill="#ff5fa2" stroke="none"/></g>` +
      emo('🥺', 162, 145, 14, 14) + emo('❤️', 156, 172, 14, 14) + bottle(34, 170, -16, '#7b2ff7') },
  bis: { n: 'Bis !', c: '#eab308', r: '#fde047',
    t: 'Le public en redemande : tu rejoues tout de suite !',
    a: () => clown({ hat: 'cone', hatc: '#ff2b4a', eyes: 'stars', mouth: 'laugh', hair: '#7b2ff7' }) + bottle(36, 176, -24, '#3ddc84', { pop: true }) + bubble(156, 30, 'BIS !', 66) + spark(170, 150, 10) + spark(150, 180, 7) + spark(184, 120, 6) },
  pirouette: { n: 'La Pirouette', c: '#8b5cf6', r: '#a78bfa',
    t: 'Le sens du jeu s’inverse ! Le dernier à crier « PIROUETTE ! » boit 1 gorgée.',
    a: () => `<path d="M30 100a70 70 0 1 1 140 0a58 58 0 1 1-116 0a46 46 0 1 1 92 0" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="7"/>` +
      clown({ hat: 'cone', hatc: '#3ddc84', eyes: 'googly', mouth: 'tongue', hair: '#ff8c1a', rot: 150, y: 104 }) + emo('🌀', 34, 34, 34) + bottle(166, 44, 160, '#ff2b4a') },
};
const SECRETS = ['espion', 'imitateur', 'mouchard'];
const CHOICE = { reine: 2, sorciere: 1, totem: 1, mime: 1 }; // le piocheur désigne qui subit le malus
const TEXTC = { bouffon: 'Quel accent ? (ex. italien)', roi: 'Ta règle (ex. pas de prénoms)' };

/* ---------- Malus en cours : ce que doit faire le joueur qui l'a ---------- */
const IC = { bouffon: '🤡', reine: '💞', sorciere: '🔮', roi: '📜', totem: '🗿', mime: '🤐', ralenti: '🐌', espion: '🕵️', imitateur: '🎭', mouchard: '👂' };
const nm = id => { const p = S.players.find(x => x.id === id); return p ? esc(p.name) : '?'; };
function malus(e, pid) {
  const by = nm(e.by), self = pid === me;
  switch (e.kind) {
    case 'bouffon': return e.txt ? `Parle avec l'accent <b>${esc(e.txt)}</b>. Oubli = 1 gorgée.` : `Parle avec l'accent imposé par ${by}. Oubli = 1 gorgée.`;
    case 'roi': return e.txt ? `Règle du roi : <b>« ${esc(e.txt)} »</b>. Infraction = 1 gorgée.` : `Respecte la règle de ${by}. Infraction = 1 gorgée.`;
    case 'reine': return `Lié${self ? '' : '(e)'} à <b>${e.who.filter(x => x !== pid).map(nm).join(', ')}</b> : quand l'un boit, l'autre boit aussi.`;
    case 'sorciere': return 'Interdit de dire « je », « oui », « non » et les pronoms. Erreur = 1 gorgée.';
    case 'totem': return "Porte le totem : petite gorgée dès qu'un autre joueur boit.";
    case 'mime': return `Copie tous les gestes de <b>${by}</b>. Oubli = 1 gorgée.`;
    case 'ralenti': return 'Réagit à tout avec 3 secondes de retard. Réaction immédiate = 1 gorgée.';
  }
  // missions secrètes : le texte n'est visible que par son propriétaire
  return self && SEC[e.id] ? `Mission secrète (touche pour voir) : <b class="spoil">${esc(SEC[e.id])}</b>` : 'Mission secrète 🤫';
}
const effectsOf = pid => (S.effects || []).filter(e => e.who === null || e.who.includes(pid));
function malusList(pid) {
  const n = Math.max(1, S.players.length), L = effectsOf(pid);
  if (!L.length) return '<div class="none">Aucun malus en cours 😇</div>';
  return L.map(e => {
    const R = ROLES[e.kind], t = Math.ceil(e.left / n);
    return `<div class="mal" style="--c:${R.c}"><span class="ic">${IC[e.kind] || '❓'}</span><div><b>${R.n}</b><span class="tl">encore ${t} tour${t > 1 ? 's' : ''}</span><br>${malus(e, pid)}</div></div>`;
  }).join('');
}
let sheetFor = null;
function renderSheet() {
  if (!sheetFor || !S.started || !S.players.some(p => p.id === sheetFor)) { $('sheet').classList.add('hide'); sheetFor = null; return; }
  $('shT').textContent = (sheetFor === me ? 'Toi' : S.players.find(p => p.id === sheetFor).name) + ' · malus';
  $('shL').innerHTML = malusList(sheetFor);
  $('sheet').classList.remove('hide');
}
const ART = {};
const face = c => {
  const R = ROLES[c] || { n: 'Joker', c: '#888', r: '#aaa', a: () => '' };
  ART[c] = ART[c] || `<div class="art"><svg viewBox="0 0 200 200">${rays(R.c, R.r)}${R.a()}</svg></div><div class="nm">${R.n}</div><div class="st">★ ★ ★</div>`;
  return ART[c];
};
const BACK = `<svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="92" fill="#ffd23f" stroke="${INK}" stroke-width="5"/>${spark(40, 50, 10)}${spark(160, 50, 10)}` +
  bottle(52, 126, -30, '#3ddc84', { k: .7 }) + bottle(148, 126, 30, '#2ec4ff', { k: .7 }) + clown({ hat: 'crown', eyes: 'stars', mouth: 'laugh', k: .7, y: 102 }) +
  `<path d="M12 148H188L178 163L188 178H12L22 163Z" fill="#ff2b4a" ${SW}/><text x="100" y="164" font-size="17" font-weight="900" text-anchor="middle" dominant-baseline="central" fill="#fff" stroke="${INK}" stroke-width="4" paint-order="stroke" font-family="Arial Black,system-ui,sans-serif">GORGÉE ROYALE</text></svg>`;
$('backFace').innerHTML = $('joinCard').innerHTML = BACK;

function ruleOf(c) {
  const R = ROLES[c] || { n: 'Joker', c: '#888', t: 'Règle à définir.' };
  if (c === 'bis' && S.streak > 1) return { ...R, t: 'ENCORE BIS !! Cul sec, puis tu rejoues.' };
  return R;
}

const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const COLORS = ['#ff2b4a', '#ffd23f', '#2ec4ff', '#3ddc84', '#ff5fa2', '#ff8c1a', '#a78bfa'];

// Titre aux lettres qui sautillent + confettis
$('title').innerHTML = ['GORGÉE', 'ROYALE'].map((w, j) => [...w].map((ch, i) =>
  `<span style="--c:${COLORS[(i + j) % 5]};--i:${i + j * 6}">${ch}</span>`).join('')).join('<br>');
if (!calm) for (let i = 0; i < 18; i++) {
  const c = document.createElement('i');
  c.className = 'conf';
  c.style.cssText = `left:${Math.random() * 100}%;background:${COLORS[i % COLORS.length]};animation-duration:${7 + Math.random() * 7}s;animation-delay:${-Math.random() * 14}s`;
  document.body.appendChild(c);
}

/* ---------- Animations ---------- */
function burst() {
  const em = ['🍾', '🍺', '🥂', '🤡', '🎉', '🎈', '✨', '🍻'];
  const r = $('slot').getBoundingClientRect();
  for (let i = 0; i < 14; i++) {
    const e = document.createElement('span');
    e.className = 'fx';
    e.textContent = em[i % em.length];
    e.style.left = r.left + r.width / 2 - 14 + 'px';
    e.style.top = r.top + r.height / 2 + 'px';
    e.style.setProperty('--dx', (Math.random() * 300 - 150) + 'px');
    e.style.setProperty('--r', (Math.random() * 720 - 360) + 'deg');
    e.style.animationDelay = Math.random() * .15 + 's';
    document.body.appendChild(e);
    setTimeout(() => e.remove(), 1600);
  }
}

// L'ancienne carte part sur le côté
function discard() {
  const f = $('front'), r = f.getBoundingClientRect();
  const g = f.cloneNode(true);
  g.removeAttribute('id');
  g.classList.add('ghost');
  g.style.cssText += `;inset:auto;left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px`;
  document.body.appendChild(g);
  g.animate([{ transform: 'none', opacity: 1 },
             { transform: 'translate(160px,40px) rotate(35deg) scale(.7)', opacity: 0 }],
            { duration: 450, easing: 'cubic-bezier(.5,0,.8,.4)' }).onfinish = () => g.remove();
}

// La nouvelle carte sort du paquet, vole jusqu'au centre et se retourne
function flyIn(onLand) {
  const inner = $('inner'), d = $('deck').getBoundingClientRect(), s = $('slot').getBoundingClientRect();
  const dx = d.left + d.width / 2 - (s.left + s.width / 2), dy = d.top + d.height / 2 - (s.top + s.height / 2);
  const sc = d.width / s.width;
  inner.getAnimations().forEach(a => a.cancel());
  inner.classList.remove('down');
  const T = (x, y, k, ry, rz) => `translate(${x}px,${y}px) scale(${k}) rotateY(${ry}deg) rotateZ(${rz}deg)`;
  inner.animate([
    { transform: T(dx, dy, sc, 180, -14) },
    { transform: T(0, -40, 1.08, 180, 6), offset: .45 },
    { transform: T(0, -24, 1.14, 95, 2), offset: .72 },
    { transform: T(0, 0, 1, 0, 0) },
  ], { duration: 900, easing: 'cubic-bezier(.25,.8,.3,1)' }).onfinish = onLand;
}

function land() {
  const sh = $('shock');
  sh.classList.remove('go'); void sh.offsetWidth; sh.classList.add('go');
  const ru = $('rule');
  ru.classList.remove('in'); void ru.offsetWidth; ru.classList.add('in');
  burst();
  $('slot').animate([{ transform: 'scale(1)' }, { transform: 'scale(1.08) rotate(-3deg)' }, { transform: 'scale(1)' }], { duration: 320 });
  if (navigator.vibrate) navigator.vibrate([40, 60, 40]);
}

// Roue du Cirque : les prénoms défilent puis s'arrêtent sur la victime
function spinNames() {
  const el = $('spin'), res = $('spinRes');
  if (!el) return;
  const names = S.players.map(p => p.name), fin = el.textContent;
  res.style.visibility = 'hidden';
  let i = Math.floor(Math.random() * names.length), d = 50;
  const tick = () => {
    if (!el.isConnected) return;
    if (d > 260) {
      el.textContent = fin; el.classList.add('hit'); res.style.visibility = '';
      if (navigator.vibrate) navigator.vibrate(80);
      return;
    }
    el.textContent = names[i++ % names.length];
    d *= 1.18;
    setTimeout(tick, d);
  };
  tick();
}

function drawDeck(myTurn) {
  const layers = Math.min(6, Math.ceil(S.left / 5));
  const stack = [];
  for (let i = 1; i <= layers; i++) stack.push(`${i * 2}px ${i * 2}px 0 0 ${i % 2 ? '#fff4d6' : INK}`);
  $('deck').style.setProperty('--stack', stack.join(',') || 'none');
  $('deck').style.opacity = S.left ? 1 : .35;
  $('deckN').textContent = S.left;
  $('deck').classList.toggle('ready', myTurn && !busy);
  if (prevLeft !== null && S.left > prevLeft + 1 && !calm) {
    const dk = $('deck');
    dk.classList.remove('shuffle'); void dk.offsetWidth; dk.classList.add('shuffle');
  }
  prevLeft = S.left;
}

/* ---------- Affichage ---------- */
const seen = new Set();

function renderLobby() {
  const n = S.players.length;
  const local = /localhost|127\.0\.0\.1/.test(location.hostname);
  $('addr').textContent = local ? "l'adresse affichée par le serveur" : location.host;
  $('shareBtn').classList.toggle('hide', local || !navigator.share);
  $('count').textContent = `${n} joueur${n > 1 ? 's' : ''}`;
  $('lobbyList').innerHTML = S.players.map((p, i) => {
    const pop = seen.has(p.id) ? '' : 'pop';
    return `<li class="${pop}" style="--c:${COLORS[i % COLORS.length]}">
      <span class="av">${esc(p.name[0].toUpperCase())}</span>
      <span class="nm">${esc(p.name)}${p.id === me ? ' <span class="you">(toi)</span>' : ''}</span>
      ${p.id === me ? '' : `<button class="x" data-k="${p.id}" title="Retirer">✕</button>`}</li>`;
  }).join('');
  S.players.forEach(p => seen.add(p.id));
  $('startBtn').disabled = n < 2;
  $('startBtn').classList.toggle('go', n >= 2);
  $('startBtn').textContent = n < 2 ? 'En attente des autres joueurs…' : '🎉 Lancer le spectacle';
  $('lobbyInfo').textContent = n < 2 ? 'Il faut au moins 2 joueurs.' : "N'importe qui peut lancer quand tout le monde est là.";
}

// Zone sous la règle : secrets, Pile ou Fesse, Roue, Totem…
function renderMini(drawer) {
  const g = S.game, gs = JSON.stringify(g), mineDraw = S.drawer === me, dn = drawer ? esc(drawer.name) : '…', c = S.card;
  const eid = 'e' + S.draws, cur = (S.effects || []).find(e => e.id === eid);
  const secTxt = SEC[eid] || '';
  const key = [S.draws, c, gs, JSON.stringify(cur), mineDraw, stake, secOpen, secTxt, picked.join(), S.players.map(p => p.id).join()].join('|');
  if (key === lastMini) return;
  const animate = lastMini !== null && gs !== lastGame && !calm;
  lastMini = key; lastGame = gs;
  let h = '';
  if (CHOICE[c]) {
    const need = CHOICE[c], chosen = cur ? cur.who.map(nm).join(' + ') : '';
    const q = { reine: '💞 Quels deux joueurs tu lies ?', sorciere: '🔮 Qui reçoit le sort ?', totem: '🗿 À qui tu donnes le totem ?', mime: '🤐 Qui devient ton mime ?' }[c];
    const cands = S.players.filter(p => c === 'reine' || p.id !== me);
    h = mineDraw
      ? `<div class="panel">${q}${need > 1 ? ' <small>(touche 2 prénoms)</small>' : ''}<div class="chips">${cands.map(p => {
          const on = need > 1 ? picked.includes(p.id) : !!(cur && cur.who.includes(p.id));
          return `<button class="chip ${on ? 'on' : ''}" data-t="${p.id}">${esc(p.name)}</button>`;
        }).join('')}</div>${chosen ? `✅ C'est noté : <b>${chosen}</b>` : ''}</div>`
      : `<div class="panel">${chosen ? `✅ ${IC[c]} ${dn} a choisi : <b>${chosen}</b>` : `⏳ ${dn} choisit qui…`}</div>`;
  } else if (TEXTC[c]) {
    const txt = cur && cur.txt ? esc(cur.txt) : '';
    h = mineDraw
      ? `<div class="panel">${IC[c]} ${TEXTC[c]}<div class="tin"><input id="tinput" maxlength="60" value="${txt}" placeholder="Écris-la ici"><button class="chip" data-x="1">OK</button></div>${txt ? `✅ Affiché chez tout le monde : <b>${txt}</b>` : ''}</div>`
      : `<div class="panel">${txt ? `${IC[c]} ${c === 'roi' ? 'Règle' : 'Accent'} : <b>${txt}</b>` : `⏳ ${dn} écrit ${c === 'roi' ? 'sa règle' : "l'accent"}…`}</div>`;
  } else if (SECRETS.includes(c)) {
    h = mineDraw
      ? `<div class="panel">🤫 Ton secret, cache ton écran !<div class="secret ${secOpen ? 'open' : ''}" data-s="1"><i>${secTxt ? esc(secTxt) : 'Chargement…'}</i><br><small>${secOpen ? 'Touche pour cacher' : 'Touche pour voir'}</small></div></div>`
      : `<div class="panel">🤫 ${dn} a reçu un secret…</div>`;
  } else if (c === 'pile') {
    if (!g) {
      h = mineDraw
        ? `<div class="panel">Ta mise :<div class="chips">${[1, 2, 3, 4, 5].map(n => `<button class="chip sm ${n === stake ? 'on' : ''}" data-k="${n}">${n}🍺</button>`).join('')}</div>` +
          `Choisis ton côté et lance :<div class="chips"><button class="chip hot" data-b="pile">🪙 PILE</button><button class="chip hot" data-b="fesse">🍑 FESSE</button></div></div>`
        : `<div class="panel">🪙 ${dn} choisit sa mise…</div>`;
    } else {
      const n = g.stake;
      h = `<div class="panel"><div class="coin ${animate ? 'spin' : ''}">${g.result === 'pile' ? '🪙' : '🍑'}</div><div class="${animate ? 'late' : ''}">` +
        `${dn} a misé ${n} sur ${g.side} → <b>${g.result.toUpperCase()} !</b><br>` +
        (g.win ? `🎉 Gagné : ${dn} distribue <b>${2 * n} gorgées</b>` : `🍺 Perdu : ${dn} boit <b>${n} gorgée${n > 1 ? 's' : ''}</b>`) + '</div></div>';
    }
  } else if (c === 'roue' && g) {
    const n = g.n * (g.mult || 1), t = esc(g.target);
    const res = !g.rerolled ? `<b>${t}</b> boit <b>${n} gorgée${n > 1 ? 's' : ''}</b>… ou relance !`
      : g.mult === 3 ? `Retombé sur <b>${t}</b> ! Triple : <b>${n} gorgées</b> 💀`
      : `Relance ! <b>${t}</b> boit le double : <b>${n} gorgées</b> 😂`;
    const btn = !g.rerolled && g.tid === me ? `<div class="chips"><button class="chip hot" data-r="1">😈 Relancer (risqué)</button></div>` : '';
    h = `<div class="panel">🎡 La roue désigne…<span class="spinname" id="spin">${t}</span><div id="spinRes">${res}${btn}</div></div>`;
  } else if (c === 'bis') {
    h = `<div class="panel">🔁 ${dn} rejoue tout de suite !</div>`;
  } else if (c === 'pirouette') {
    h = `<div class="panel">🌀 Sens du jeu inversé : ${S.dir < 0 ? '⬅️' : '➡️'}</div>`;
  }
  $('mini').innerHTML = h;
  if (c === 'roue' && g && animate) spinNames();
}

function render() {
  const mine = S.players.find(p => p.id === me);
  $('join').classList.toggle('hide', !!mine);
  $('lobby').classList.toggle('hide', !mine || S.started);
  $('game').classList.toggle('hide', !mine || !S.started);
  if (!mine) {
    $('already').textContent = S.players.length
      ? `Déjà sous le chapiteau : ${S.players.map(p => p.name).join(', ')}`
      : 'Sois le premier à entrer !';
    return;
  }
  if (!S.started) { renderSheet(); return renderLobby(); }

  const cur = S.players[S.turn];
  $('players').innerHTML = S.players.map((p, i) =>
    `<span class="pl ${i === S.turn ? 'now' : ''}" data-p="${p.id}">${i === S.turn ? '👉 ' : ''}${esc(p.name)}${p.id === me ? ' (toi)' : ''}<i>${effectsOf(p.id).map(e => IC[e.kind] || '').join('')}</i></span>`)
    .join(`<span class="arr">${S.dir < 0 ? '←' : '→'}</span>`);

  const drawer = S.players.find(p => p.id === S.drawer);
  const changed = S.draws !== lastDraw;
  const isNew = lastDraw !== null && changed && !!S.card;
  if (changed) { secOpen = false; stake = 2; picked = []; }
  if (S.card) {
    const R = ruleOf(S.card);
    if (changed) {
      const hadCard = !$('inner').classList.contains('down');
      if (isNew && hadCard && !calm) discard();
      $('front').style.setProperty('--c', R.c);
      $('front').innerHTML = face(S.card);
    }
    $('rule').style.setProperty('--c', R.tc || R.c);
    $('rule').innerHTML = `<b>${R.n}</b><span>${drawer ? `<span class="who">${esc(drawer.name)}</span> : ` : ''}${R.t}</span>${R.m ? `<small>${R.m}</small>` : ''}`;
    if (isNew && !calm) {
      $('rule').style.opacity = 0; // la règle apparaît quand la carte atterrit
      flyIn(() => { $('rule').style.opacity = ''; land(); });
    } else if (changed) {
      $('inner').classList.remove('down');
      if (isNew) land();
    }
  } else {
    $('inner').getAnimations().forEach(a => a.cancel());
    $('inner').classList.add('down');
    $('rule').style.setProperty('--c', '#ff2b4a');
    $('rule').style.opacity = '';
    $('rule').innerHTML = '<span>Que le spectacle commence ! Touche le paquet ou le bouton pour piocher.</span>';
  }
  lastDraw = S.draws;

  // Je récupère le texte de mes missions secrètes si je ne l'ai pas (ex. page rechargée)
  const missing = (S.effects || []).filter(e => e.priv && e.who.includes(me) && !SEC[e.id]).map(e => e.id).join();
  if (missing && askedSec !== missing) {
    askedSec = missing;
    post('secret').catch(() => {});
  }
  renderMini(drawer);

  // Mes malus, toujours visibles sur ma page
  const mineHtml = '<b>🎯 Tes malus</b>' + malusList(me);
  if ($('mine').dataset.h !== mineHtml) { $('mine').innerHTML = mineHtml; $('mine').dataset.h = mineHtml; }
  renderSheet();

  const myTurn = !!cur && cur.id === me;
  drawDeck(myTurn);
  $('drawBtn').disabled = !myTurn || busy;
  $('drawBtn').classList.toggle('go', myTurn);
  $('drawBtn').textContent = myTurn ? (S.card === 'bis' && S.drawer === me ? '🔁 Bis ! Repioche' : '🤡 À toi ! Piocher') : `Au tour de ${cur ? cur.name : '…'}`;
  if (myTurn && !wasMyTurn && navigator.vibrate) navigator.vibrate(120);
  wasMyTurn = myTurn;
  $('info').textContent = `🎪 ${S.left} carte${S.left > 1 ? 's' : ''} restante${S.left > 1 ? 's' : ''}`;
}

/* ---------- Échanges avec le serveur ---------- */
async function post(a, data = {}) {
  const r = await fetch('/action/' + a, { method: 'POST', body: JSON.stringify({ id: me, ...data }) });
  const j = await r.json();
  if (j.secrets) SEC = { ...SEC, ...j.secrets };
  if (j.state) apply(j.state); // pas besoin d'attendre la mise à jour générale
  if (j.error) alert(j.error);
  return j;
}

// N'applique un état que s'il est plus récent que celui qu'on a déjà
function apply(st) {
  if (S && st.v < S.v) return;
  S = st;
  render();
}

async function draw() {
  const cur = S && S.players[S.turn];
  if (busy || !cur || cur.id !== me) return;
  busy = true;
  $('deck').classList.add('lift'); // réaction immédiate au toucher
  $('deck').classList.remove('ready');
  $('drawBtn').disabled = true;
  try { await post('draw'); }
  catch (e) { alert('Connexion lente, réessaie !'); }
  finally { busy = false; $('deck').classList.remove('lift'); if (S) render(); }
}

$('joinBtn').onclick = async () => {
  const j = await post('join', { name: $('name').value });
  if (j.id) { me = j.id; localStorage.setItem('pid', me); if (S) render(); }
};
$('name').onkeydown = e => { if (e.key === 'Enter') $('joinBtn').click(); };
$('drawBtn').onclick = draw;
$('deck').onclick = draw;
$('skipBtn').onclick = () => post('skip');
$('resetBtn').onclick = () => confirm('Retourner au salon pour une nouvelle partie ?') && post('reset');
$('leaveBtn').onclick = $('leaveBtn2').onclick = () => confirm('Quitter la partie ?') && post('leave');
$('startBtn').onclick = () => post('start');
$('shareBtn').onclick = () => navigator.share({ title: 'Gorgée Royale 🤡🍾', text: 'Viens jouer à Gorgée Royale !', url: location.origin }).catch(() => {});
// Petit signal toutes les 5 min : l'hébergeur gratuit ne met pas le jeu en veille pendant la partie
setInterval(() => fetch('/ping').catch(() => {}), 5 * 60 * 1000);
$('lobbyList').onclick = e => {
  const b = e.target.closest('[data-k]');
  if (b && confirm('Retirer ce joueur ?')) post('kick', { target: b.dataset.k });
};
// Touche un prénom : sa fiche de malus
$('players').onclick = e => { const p = e.target.closest('[data-p]'); if (p) { sheetFor = p.dataset.p; renderSheet(); } };
document.addEventListener('click', e => { const s = e.target.closest('.spoil'); if (s) s.classList.toggle('open'); });
$('sheet').onclick = e => { if (e.target === $('sheet') || e.target.id === 'sheetX') { sheetFor = null; renderSheet(); } };
$('mini').onkeydown = e => { if (e.key === 'Enter' && e.target.id === 'tinput') post('choose', { txt: e.target.value }); };
$('mini').onclick = e => {
  const b = e.target.closest('button,[data-s]');
  if (!b) return;
  if (b.dataset.t) { // choix des joueurs visés
    const t = b.dataset.t;
    if (CHOICE[S.card] > 1) {
      picked = picked.includes(t) ? picked.filter(x => x !== t) : [...picked, t].slice(-2);
      if (picked.length === 2) post('choose', { targets: picked }); else render();
    } else post('choose', { targets: [t] });
  }
  else if (b.dataset.x) post('choose', { txt: $('tinput').value });
  else if (b.dataset.k) { stake = +b.dataset.k; render(); }
  else if (b.dataset.b) post('bet', { stake, side: b.dataset.b });
  else if (b.dataset.r) post('reroll');
  else if (b.dataset.s) { secOpen = !secOpen; render(); }
};

let es;
function connect() {
  es = new EventSource('/events');
  es.onmessage = e => { $('offline').classList.add('hide'); apply(JSON.parse(e.data)); };
  es.onerror = () => $('offline').classList.remove('hide');
}
connect();
// Au retour de veille du téléphone, on rouvre la connexion si elle est morte
document.addEventListener('visibilitychange', () => {
  if (!document.hidden && es.readyState === EventSource.CLOSED) connect();
});
</script>
</body>
</html>
'''.encode('utf-8')

# Le paquet : rôle -> nombre d'exemplaires (noms, règles et dessins sont dans index.html)
DECK = {
    'bouffon': 2, 'voleur': 2, 'reine': 2, 'sorciere': 2, 'roi': 1, 'totem': 1,
    'tyran': 2, 'heros': 2, 'duel': 2,
    'espion': 2, 'imitateur': 1, 'mouchard': 1, 'pile': 2, 'roue': 2,
    'ralenti': 1, 'mime': 2, 'texto': 1, 'bis': 1, 'pirouette': 2,
}
# Mots secrets du Clown espion
WORDS = ['ornithorynque', 'pédalo', 'raclette', 'trottinette', 'moustache', 'hamster', 'cornichon',
         'slip', 'licorne', 'saucisson', 'accordéon', 'tracteur', 'camembert', 'crocodile',
         'chaussette', 'pingouin', 'kangourou', 'tutu', 'girafe', 'perruque', 'flamant rose',
         'aubergine', 'yodel', 'patate', 'trampoline', 'moule-frite', 'bigoudi', 'cactus']
# Mots interdits du Mouchard (des mots que tout le monde dit sans y penser)
TICS = ['genre', 'attends', 'grave', 'en vrai', 'du coup', 'carrément', 'ouais', "j'avoue",
        'trop', 'sérieux', 'bref', 'vas-y', 'non mais', 'franchement']
# Malus qui durent : rôle -> nombre de tours
ROUNDS = {'bouffon': 1, 'reine': 2, 'sorciere': 1, 'roi': 3, 'totem': 2, 'mime': 1,
          'ralenti': 1, 'espion': 1, 'imitateur': 1, 'mouchard': 2}
CHOICE = {'reine': 2, 'sorciere': 1, 'totem': 1, 'mime': 1}  # le piocheur choisit qui (nombre de joueurs)
TEXT = ('bouffon', 'roi')  # le piocheur peut écrire l'accent / la règle


def new_deck():
    d = [r for r, n in DECK.items() for _ in range(n)]
    random.shuffle(d)
    return d


def fresh(started):
    # effects : malus en cours {id, kind, who (liste d'ids, None = tout le monde), by, left (pioches restantes), txt, priv}
    # priv : textes secrets des malus privés (jamais envoyés aux autres)
    return dict(deck=new_deck(), card=None, drawer=None, turn=0, started=started,
                dir=1, streak=0, game=None, effects=[], priv={})


def my_secrets(me):
    return {e['id']: state['priv'][e['id']] for e in state['effects']
            if e['priv'] and me['id'] in e['who'] and e['id'] in state['priv']}


state = {'players': [], 'draws': 0}  # draws : numéro de la pioche (sert aux animations)
state.update(fresh(False))
lock = threading.Lock()
cond = threading.Condition(lock)
version = 0


def public_obj():
    s = dict(state)
    s['left'] = len(s.pop('deck'))
    s.pop('priv')  # les secrets ne sont envoyés qu'à leur propriétaire
    s['v'] = version  # numéro de mise à jour : le téléphone ignore les états plus anciens
    return s


def public_state():
    return json.dumps(public_obj(), ensure_ascii=False)


def act(a, body):
    ps = state['players']
    idx = next((i for i, p in enumerate(ps) if p['id'] == body.get('id')), -1)
    me = ps[idx] if idx >= 0 else None
    if a == 'join':
        name = str(body.get('name') or '').strip()[:16] or 'Joueur'
        while any(p['name'] == name for p in ps):
            name += '+'
        pid = '%08x' % random.getrandbits(32)
        ps.append({'id': pid, 'name': name})
        return {'id': pid}
    if a == 'kick':  # retirer un joueur depuis le salon (ex. téléphone éteint)
        idx = next((i for i, p in enumerate(ps) if p['id'] == body.get('target')), -1)
        a = 'leave'
    if a == 'leave':
        if idx < 0:
            return {}
        gone = ps.pop(idx)['id']
        keep = []
        for e in state['effects']:  # ses malus disparaissent avec lui
            if e['who'] is not None:
                e['who'] = [x for x in e['who'] if x != gone]
            if e['who'] == [] or (e['kind'] == 'reine' and len(e['who']) < 2) or (e['kind'] == 'mime' and e['by'] == gone):
                continue
            keep.append(e)
        state['effects'] = keep
        if idx < state['turn']:
            state['turn'] -= 1
        if state['turn'] >= len(ps):
            state['turn'] = 0
        return {}
    if a == 'start':
        if len(ps) < 2:
            return {'error': 'Il faut au moins 2 joueurs'}
        state.update(fresh(True))
        return {}
    if a == 'draw':
        if not state['started'] or not me or idx != state['turn']:
            return {'error': "Ce n'est pas ton tour"}
        if not state['deck']:
            state['deck'] = new_deck()
        for e in state['effects']:  # chaque pioche use les malus en cours
            e['left'] -= 1
        state['effects'] = [e for e in state['effects'] if e['left'] > 0]
        state['priv'] = {k: v for k, v in state['priv'].items() if any(e['id'] == k for e in state['effects'])}
        again = state['card'] == 'bis' and state['drawer'] == me['id']
        card = state['deck'].pop()
        state.update(card=card, drawer=me['id'], game=None,
                     streak=state['streak'] + 1 if again else 1)
        state['draws'] += 1
        others = [p for p in ps if p is not me] or [me]
        secret = None
        if card == 'espion':
            secret = 'Ton mot : « %s »' % random.choice(WORDS)
        elif card == 'imitateur':
            secret = 'Imite : %s' % random.choice(others)['name']
        elif card == 'mouchard':
            secret = 'Cible : %s · mot interdit : « %s »' % (random.choice(others)['name'], random.choice(TICS))
        elif card == 'roue':
            t = random.choice(ps)
            state['game'] = {'tid': t['id'], 'target': t['name'], 'n': random.randint(1, 4), 'rerolled': False}
        elif card == 'pirouette':
            state['dir'] = -state['dir']
        eid = 'e%d' % state['draws']
        if card in TEXT:  # malus pour tout le monde
            state['effects'].append({'id': eid, 'kind': card, 'who': None, 'by': me['id'],
                                     'left': ROUNDS[card] * len(ps), 'txt': '', 'priv': False})
        elif card == 'ralenti' or secret:  # malus (ou mission secrète) du piocheur
            state['effects'].append({'id': eid, 'kind': card, 'who': [me['id']], 'by': me['id'],
                                     'left': ROUNDS[card] * len(ps), 'txt': '', 'priv': bool(secret)})
            if secret:
                state['priv'][eid] = secret
        if card != 'bis':  # Bis : le même joueur rejoue
            state['turn'] = (state['turn'] + state['dir']) % len(ps)
        return {'secrets': my_secrets(me)} if secret else {}
    if a == 'secret':  # un joueur redemande ses secrets (ex. page rechargée)
        return {'secrets': my_secrets(me)} if me else {}
    if a == 'choose':  # le piocheur désigne les joueurs visés, ou écrit l'accent / la règle
        c = state['card']
        if not me or state['drawer'] != me['id'] or (c not in CHOICE and c not in TEXT):
            return {'error': 'Impossible'}
        eid = 'e%d' % state['draws']
        if c in TEXT:
            for e in state['effects']:
                if e['id'] == eid:
                    e['txt'] = str(body.get('txt') or '').strip()[:60]
            return {}
        raw = body.get('targets')
        ids = [t for t in dict.fromkeys(raw if isinstance(raw, list) else []) if any(p['id'] == t for p in ps)]
        if len(ids) != CHOICE[c] or (c != 'reine' and me['id'] in ids):
            return {'error': 'Choisis %d joueur%s' % (CHOICE[c], 's' if CHOICE[c] > 1 else '')}
        # un nouveau choix remplace l'ancien ; un seul totem à la fois
        state['effects'] = [e for e in state['effects'] if e['id'] != eid and not (c == 'totem' and e['kind'] == 'totem')]
        state['effects'].append({'id': eid, 'kind': c, 'who': ids, 'by': me['id'],
                                 'left': ROUNDS[c] * len(ps), 'txt': '', 'priv': False})
        return {}
    if a == 'bet':  # Pile ou Fesse
        if not me or state['card'] != 'pile' or state['drawer'] != me['id'] or state['game']:
            return {'error': 'Impossible'}
        try:
            stake = max(1, min(5, int(body.get('stake', 1))))
        except (TypeError, ValueError):
            stake = 1
        side = 'fesse' if body.get('side') == 'fesse' else 'pile'
        res = random.choice(['pile', 'fesse'])
        state['game'] = {'stake': stake, 'side': side, 'result': res, 'win': side == res}
        return {}
    if a == 'reroll':  # La Roue du Cirque : la victime tente sa chance
        g = state['game']
        if not me or state['card'] != 'roue' or not g or g.get('rerolled') or g['tid'] != me['id']:
            return {'error': 'Impossible'}
        t = random.choice(ps)
        state['game'] = dict(g, tid=t['id'], target=t['name'], rerolled=True, first=g['target'],
                             mult=3 if t['id'] == g['tid'] else 2)
        return {}
    if a == 'skip':
        if ps:
            state['turn'] = (state['turn'] + state['dir']) % len(ps)
        return {}
    if a == 'reset':  # nouvelle partie : retour au salon
        state.update(fresh(False))
        return {}
    return {'error': 'Action inconnue'}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        global version
        if self.path == '/events':
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('X-Accel-Buffering', 'no')  # pas de mise en tampon chez l'hébergeur
            self.end_headers()
            seen = -1
            try:
                while True:
                    with cond:
                        if seen == version:
                            cond.wait(25)
                        if seen == version:
                            msg = ':\n\n'  # maintien de connexion
                        else:
                            seen = version
                            msg = 'data: ' + public_state() + '\n\n'
                    self.wfile.write(msg.encode())
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, OSError):
                return
        if self.path.startswith('/ping'):  # petit signal pour que l'hébergeur ne mette pas le jeu en veille
            self.send_response(200)
            self.send_header('Content-Length', '2')
            self.end_headers()
            self.wfile.write(b'ok')
            return
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(PAGE)

    def do_POST(self):
        global version
        if not self.path.startswith('/action/'):
            self.send_error(404)
            return
        n = min(int(self.headers.get('Content-Length') or 0), 2000)
        try:
            body = json.loads(self.rfile.read(n) or b'{}')
        except ValueError:
            body = {}
        a = self.path[8:]
        with cond:
            out = act(a, body)
            if a != 'secret':  # simple lecture : rien ne change pour les autres
                version += 1
                cond.notify_all()
            out['state'] = public_obj()  # le joueur qui agit reçoit tout de suite le nouvel état
            data = json.dumps(out, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def local_ips():
    ips = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('10.255.255.255', 1))  # aucun paquet envoyé
        ips.add(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        ips.update(i[4][0] for i in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET))
    except OSError:
        pass
    return sorted(ip for ip in ips if not ip.startswith('127.'))


if __name__ == '__main__':
    srv = ThreadingHTTPServer(('0.0.0.0', PORT), H)
    srv.daemon_threads = True
    print("\nJeu lancé ! Sur chaque téléphone connecté au partage de connexion, ouvrir :")
    for ip in local_ips():
        print('   http://%s:%d' % (ip, PORT))
    print()
    srv.serve_forever()
