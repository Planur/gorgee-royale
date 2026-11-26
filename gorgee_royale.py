# Jeu de cartes à boire — serveur minimal en Python 3 (aucune bibliothèque à installer)
# Version tout-en-un (la page du jeu est incluse). Lancer : python gorgee_royale.py  (ou ▶ dans Pydroid 3)   puis ouvrir l'adresse affichée sur chaque téléphone.
import json, os, random, socket, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PORT = int(os.environ.get('PORT', 8080))
PAGE = r'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#16002e">
<title>Gorgée Royale</title>
<style>
:root{--pink:#ff2d95;--green:#2dff8f;--red:#ff3b4f;--yellow:#ffe14d;--violet:#8b3dff;--bg:#16002e;--txt:#fff7fb}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;min-height:100%}
body{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--txt);background:var(--bg);min-height:100vh;display:flex;flex-direction:column;align-items:center;padding:18px 16px 28px;overflow-x:hidden}
/* fond : taches de couleur qui bougent */
body::before,body::after{content:"";position:fixed;z-index:-1;width:70vmax;height:70vmax;border-radius:50%;filter:blur(70px);opacity:.55;animation:float 14s ease-in-out infinite alternate}
body::before{background:radial-gradient(circle,var(--pink),transparent 65%);top:-30vmax;left:-25vmax}
body::after{background:radial-gradient(circle,var(--green),transparent 65%);bottom:-35vmax;right:-30vmax;animation-delay:-7s}
@keyframes float{to{transform:translate(12vmax,10vmax) scale(1.15)}}

.title{font-size:2.3rem;font-weight:900;letter-spacing:.02em;margin:4px 0 0;line-height:1;text-align:center;
  background:linear-gradient(90deg,var(--pink),var(--yellow),var(--green),var(--pink));background-size:300% 100%;
  -webkit-background-clip:text;background-clip:text;color:transparent;animation:shine 6s linear infinite;
  filter:drop-shadow(0 0 14px #ff2d9588)}
@keyframes shine{to{background-position:300% 0}}
.tag{font-size:.85rem;opacity:.85;margin:6px 0 14px;letter-spacing:.15em;text-transform:uppercase}

.box{width:100%;max-width:420px}
input,button{font:inherit;border:0;border-radius:16px;padding:14px 16px}
input{width:100%;margin-bottom:12px;background:#ffffff14;color:var(--txt);border:2px solid var(--pink);box-shadow:0 0 16px #ff2d9566;font-size:1.1rem;outline:none}
input::placeholder{color:#ffffff88}
.big{width:100%;font-size:1.25rem;font-weight:900;letter-spacing:.04em;text-transform:uppercase;color:#fff;cursor:pointer;
  background:linear-gradient(135deg,var(--pink),var(--red));box-shadow:0 6px 0 #a3002f,0 0 26px #ff2d95aa;transition:transform .1s}
.big:active{transform:translateY(4px);box-shadow:0 2px 0 #a3002f,0 0 20px #ff2d95aa}
.big.go{animation:pulse 1.1s ease-in-out infinite}
@keyframes pulse{50%{transform:scale(1.04);box-shadow:0 6px 0 #a3002f,0 0 44px #ff2d95}}
.big:disabled{background:#ffffff1c;box-shadow:none;color:#ffffffaa;animation:none;text-transform:none;font-weight:600;font-size:1rem}

.players{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px;justify-content:center}
.pl{padding:6px 12px;border-radius:999px;background:#ffffff14;border:1px solid #ffffff2a;font-size:.9rem;transition:all .3s}
.pl.now{background:var(--green);color:#06210f;font-weight:800;border-color:var(--green);box-shadow:0 0 18px var(--green);transform:scale(1.08)}

.stage{perspective:900px;position:relative}
.card{width:180px;height:254px;margin:4px auto 16px;background:#fff;border-radius:18px;position:relative;display:flex;align-items:center;justify-content:center;font-size:4.4rem;font-weight:900;
  box-shadow:0 0 0 4px #fff,0 0 34px var(--glow,#ff2d95),0 12px 30px #0009;--glow:var(--pink)}
.card.flip{animation:flip .6s cubic-bezier(.2,1.4,.4,1)}
@keyframes flip{from{transform:rotateY(100deg) scale(.7);opacity:.3}to{transform:none;opacity:1}}
.card .c{position:absolute;font-size:1.45rem;line-height:1.05;text-align:center}
.card .tl{top:12px;left:13px}.card .br{bottom:12px;right:13px;transform:rotate(180deg)}
.card .emo{font-size:5rem;filter:drop-shadow(0 4px 6px #0003)}
.red{color:#e8003d;--glow:var(--pink)}.black{color:#120020;--glow:var(--green)}
.card.back{background:repeating-linear-gradient(45deg,var(--pink) 0 14px,var(--violet) 14px 28px);box-shadow:0 0 0 6px #fff,0 0 34px var(--pink),0 12px 30px #0009;font-size:3.6rem}

/* table de jeu : paquet + carte en 3D */
.table{display:flex;align-items:center;justify-content:center;gap:20px;margin:4px 0 16px}
.deck{position:relative;width:78px;height:110px;flex:none;cursor:pointer}
.deck .pile{position:absolute;inset:0;border-radius:10px;border:3px solid #fff;font-size:1.8rem;display:flex;align-items:center;justify-content:center;
  background:repeating-linear-gradient(45deg,var(--pink) 0 8px,var(--violet) 8px 16px);
  box-shadow:var(--stack,none),0 0 20px #ff2d9588;transition:transform .15s}
.deck.lift .pile{transform:translateY(-10px) rotate(-6deg) scale(1.06)}
.deck.ready .pile{animation:wiggle 1.4s ease-in-out infinite}
@keyframes wiggle{0%,70%,100%{transform:none}78%{transform:rotate(-5deg) translateY(-4px)}86%{transform:rotate(5deg) translateY(-4px)}94%{transform:rotate(-2deg)}}
.deck.shuffle .pile{animation:shuffle .7s ease-in-out}
@keyframes shuffle{25%{transform:translateX(-14px) rotate(-10deg)}50%{transform:translateX(14px) rotate(10deg)}75%{transform:translateX(-8px) rotate(-4deg)}}
.deck .n{position:absolute;bottom:-12px;right:-12px;background:var(--yellow);color:#2a1a00;font-weight:900;font-size:.85rem;border-radius:999px;padding:3px 8px;box-shadow:0 0 10px #ffe14d99}
.slot{position:relative;width:170px;height:240px;perspective:1100px;flex:none}
.inner{position:absolute;inset:0;transform-style:preserve-3d;will-change:transform}
.inner.down{transform:rotateY(180deg)}
.face{position:absolute;inset:0;border-radius:16px;-webkit-backface-visibility:hidden;backface-visibility:hidden;display:flex;align-items:center;justify-content:center}
.front{background:#fff;font-size:4.2rem;font-weight:900;box-shadow:0 0 0 4px #fff,0 0 34px var(--glow),0 12px 30px #0009;--glow:var(--pink)}
.front .c{position:absolute;font-size:1.4rem;line-height:1.05;text-align:center}
.front .tl{top:11px;left:12px}.front .br{bottom:11px;right:12px;transform:rotate(180deg)}
.front .emo{font-size:4.8rem;filter:drop-shadow(0 4px 6px #0003)}
.back{transform:rotateY(180deg);font-size:3.4rem;border:5px solid #fff;
  background:repeating-linear-gradient(45deg,var(--pink) 0 14px,var(--violet) 14px 28px);box-shadow:0 0 30px #ff2d95,0 12px 30px #0009}
.ghost{position:fixed;z-index:8;pointer-events:none;border-radius:16px}
.shock{position:absolute;inset:-10px;border-radius:24px;border:4px solid var(--yellow);pointer-events:none;opacity:0}
.shock.go{animation:shock .7s ease-out}
@keyframes shock{from{opacity:.9;transform:scale(.8)}to{opacity:0;transform:scale(1.6)}}
.rule.in{animation:ruleIn .45s cubic-bezier(.2,1.3,.4,1) both}
@keyframes ruleIn{from{opacity:0;transform:translateY(18px) scale(.95)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}

.rule{text-align:center;min-height:5em;padding:12px 14px;margin-bottom:14px;border-radius:18px;background:#ffffff10;border:1px solid #ffffff22;backdrop-filter:blur(6px)}
.rule b{display:block;font-size:1.5rem;font-weight:900;margin-bottom:4px;text-transform:uppercase;letter-spacing:.03em}
.rule.red b{color:var(--pink);text-shadow:0 0 14px var(--pink)}
.rule.black b{color:var(--green);text-shadow:0 0 14px var(--green)}
.rule span{font-size:1.05rem;line-height:1.4;color:var(--txt)}
.rule .who{color:var(--yellow);font-weight:800}

.totem{background:linear-gradient(90deg,#ffe14d22,#ff2d9522);border:2px solid var(--yellow);box-shadow:0 0 18px #ffe14d66;border-radius:16px;padding:10px;text-align:center;margin:0 0 14px;font-size:1rem}
.pick{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:0 0 14px}
.pick button{background:var(--yellow);color:#2a1a00;font-weight:800;padding:10px 14px;box-shadow:0 0 14px #ffe14d88;cursor:pointer}
.info{text-align:center;font-size:.9rem;opacity:.75;margin:10px 0}
.row{display:flex;gap:8px;justify-content:center;margin-top:16px;flex-wrap:wrap}
.sec{background:transparent;color:var(--txt);border:1px solid #ffffff44;padding:9px 12px;font-size:.85rem;cursor:pointer}
.hide{display:none!important}

/* salon d'attente */
.invite{text-align:center;font-size:.95rem;line-height:1.5;padding:12px;border-radius:16px;border:2px dashed var(--green);background:#2dff8f14;margin-bottom:16px}
.share{display:block;margin:10px auto 0;background:var(--green);color:#06210f;font-weight:800;padding:10px 16px;cursor:pointer;box-shadow:0 0 14px #2dff8f88}
.invite b{font-size:1.2rem;color:var(--green);text-shadow:0 0 12px var(--green);word-break:break-all}
.lob{text-align:center;font-size:1.3rem;font-weight:900;margin:0 0 10px;text-transform:uppercase;letter-spacing:.04em}
.lobby{list-style:none;padding:0;margin:0 0 18px;display:flex;flex-direction:column;gap:8px}
.lobby li{display:flex;align-items:center;gap:12px;padding:12px 14px;border-radius:16px;background:#ffffff12;border:2px solid var(--c);box-shadow:0 0 14px color-mix(in srgb,var(--c) 45%,transparent);font-size:1.1rem;font-weight:700}
.lobby li.pop{animation:pop .5s cubic-bezier(.2,1.6,.4,1)}
@keyframes pop{from{transform:scale(.4) translateY(20px);opacity:0}}
.lobby .av{width:36px;height:36px;border-radius:50%;background:var(--c);color:#16002e;display:flex;align-items:center;justify-content:center;font-weight:900;flex:none}
.lobby .nm{flex:1}
.lobby .x{background:transparent;color:#ffffff99;padding:4px 8px;font-size:1rem;cursor:pointer}
.lobby .you{font-size:.8rem;color:var(--yellow)}

/* petites bulles qui s'envolent à chaque pioche */
.fx{position:fixed;pointer-events:none;font-size:1.8rem;z-index:9;animation:up 1.3s ease-out forwards}
@keyframes up{to{transform:translate(var(--dx),-60vh) rotate(var(--r));opacity:0}}
</style>
</head>
<body>
<div class="title">GORGÉE<br>ROYALE</div>
<div class="tag">pioche · trinque · règne</div>

<div id="join" class="box hide">
  <div class="stage"><div class="card back">👑</div></div>
  <input id="name" placeholder="Ton prénom" maxlength="16" autocomplete="off">
  <button class="big go" id="joinBtn">Entrer dans la cour</button>
  <p class="info" id="already">Tous les joueurs ouvrent la même adresse.</p>
</div>

<div id="lobby" class="box hide">
  <div class="invite">📲 Invite tes potes, ils ouvrent :<br><b id="addr"></b>
    <button class="share hide" id="shareBtn">📤 Envoyer le lien</button></div>
  <h2 class="lob">👑 La cour · <span id="count"></span></h2>
  <ul id="lobbyList" class="lobby"></ul>
  <button class="big" id="startBtn">Lancer la partie</button>
  <p class="info" id="lobbyInfo"></p>
  <div class="row"><button class="sec" id="leaveBtn2">Quitter</button></div>
</div>

<div id="game" class="box hide">
  <div id="players" class="players"></div>
  <div class="table">
    <div id="deck" class="deck"><div class="pile">👑</div><span id="deckN" class="n"></span></div>
    <div id="slot" class="slot">
      <div id="inner" class="inner down">
        <div id="front" class="face front"></div>
        <div class="face back">👑</div>
      </div>
      <div id="shock" class="shock"></div>
    </div>
  </div>
  <div id="rule" class="rule"></div>
  <div id="pick" class="pick"></div>
  <div id="totem" class="totem hide"></div>
  <button class="big" id="drawBtn">Piocher</button>
  <p id="info" class="info"></p>
  <div class="row">
    <button class="sec" id="skipBtn">Passer le tour</button>
    <button class="sec" id="resetBtn">Nouvelle partie</button>
    <button class="sec" id="leaveBtn">Quitter</button>
  </div>
</div>

<p id="offline" class="info hide">Connexion perdue, reconnexion…</p>

<script>
const $ = id => document.getElementById(id);
let me = localStorage.getItem('pid');
let S = null, lastKey = null, wasMyTurn = false, prevLeft = null, busy = false;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

// Nom, effet (1 ou 2 lignes) et emoji de chaque carte
function rule(card) {
  const v = card[0], s = card.slice(1), red = s === '♥' || s === '♦';
  if ('2345'.includes(v)) {
    const n = +v;
    if (red) return [`${n} de ${s}`, `Distribue ${n} gorgée${n > 1 ? 's' : ''} comme tu veux entre les autres.`, s];
    const h = Math.floor(n / 2);
    return [`${n} de ${s}`, `Bois ${h} gorgée${h > 1 ? 's' : ''}.`, s];
  }
  if (card === 'R♥') return ['Le Totem', "Donne le totem à un joueur : pendant 2 tours, il boit une petite gorgée dès qu'un autre boit.", '🗿'];
  const R = {
    V: red ? ['Le Bouffon', "Tout le monde parle avec un accent imposé. Qui l'oublie boit 1 gorgée.", '🤡']
           : ['Le Voleur', 'Choisis un joueur : il te donne 1 gorgée de son verre ou boit 1 gorgée (son choix).', '🦹'],
    D: red ? ['La Reine', "Lie deux joueurs : quand l'un boit, l'autre boit aussi.", '👸']
           : ['La Sorcière', 'Le joueur visé ne dit plus « je », « oui », « non » ni aucun pronom. Erreur = 1 gorgée.', '🧙‍♀️'],
    R: red ? ['Le Roi juste', "Crée une règle (ex. pas de prénoms). Qui l'enfreint boit 1 gorgée.", '🤴']
           : ['Le Tyran', 'Impose un gage simple (ex. pas de prénoms pendant 2 tours). Qui refuse boit 2 gorgées.', '😈'],
    A: red ? ['Le Héros', 'Tout le monde boit 1 gorgée, sauf toi.', '🦸']
           : ['Le Duel', 'Défie un joueur à pierre-feuille-ciseaux. Le perdant boit 3 gorgées.', '⚔️'],
  };
  return R[v] || ['Joker', 'Règle à définir.', '🃏'];
}

const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function burst() {
  const em = ['🍻', '🍺', '🥂', '✨', '🔥', '💖', '🎉'];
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
  g.style.cssText = `inset:auto;left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px`;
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

function land(figure) {
  const sh = $('shock');
  sh.classList.remove('go'); void sh.offsetWidth; sh.classList.add('go');
  const ru = $('rule');
  ru.classList.remove('in'); void ru.offsetWidth; ru.classList.add('in');
  burst();
  if (figure) $('slot').animate([{ transform: 'scale(1)' }, { transform: 'scale(1.07)' }, { transform: 'scale(1)' }], { duration: 300 });
  if (navigator.vibrate) navigator.vibrate(figure ? [40, 60, 40] : 30);
}

function drawDeck(myTurn) {
  const layers = Math.min(6, Math.ceil(S.left / 5));
  const stack = [];
  for (let i = 1; i <= layers; i++) stack.push(`${i * 2}px ${i * 2}px 0 0 ${i % 2 ? '#e6d9ff' : '#fff'}`);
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

const COLORS = ['#ff2d95', '#2dff8f', '#ffe14d', '#ff3b4f', '#8b3dff', '#2de1ff'];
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
  $('startBtn').textContent = n < 2 ? 'En attente des autres joueurs…' : '🚀 Lancer la partie';
  $('lobbyInfo').textContent = n < 2 ? 'Il faut au moins 2 joueurs.' : "N'importe qui peut lancer quand tout le monde est là.";
}

function render() {
  const mine = S.players.find(p => p.id === me);
  $('join').classList.toggle('hide', !!mine);
  $('lobby').classList.toggle('hide', !mine || S.started);
  $('game').classList.toggle('hide', !mine || !S.started);
  if (!mine) {
    $('already').textContent = S.players.length
      ? `Déjà dans la cour : ${S.players.map(p => p.name).join(', ')}`
      : 'Sois le premier à entrer !';
    return;
  }
  if (!S.started) return renderLobby();

  const cur = S.players[S.turn];
  $('players').innerHTML = S.players.map((p, i) =>
    `<span class="pl ${i === S.turn ? 'now' : ''}">${i === S.turn ? '👉 ' : ''}${esc(p.name)}${p.id === me ? ' (toi)' : ''}</span>`).join('');

  const drawer = S.players.find(p => p.id === S.drawer);
  const key = S.card + '|' + S.left;
  const isNew = lastKey !== null && key !== lastKey;
  if (S.card) {
    const v = S.card[0], s = S.card.slice(1), cls = s === '♥' || s === '♦' ? 'red' : 'black';
    const [title, txt, emo] = rule(S.card);
    const center = '2345'.includes(v) ? s : `<span class="emo">${emo}</span>`;
    const hadCard = !$('inner').classList.contains('down');
    if (isNew && hadCard && !calm) discard();
    $('front').className = 'face front ' + cls;
    $('front').innerHTML = `<span class="c tl">${v}<br>${s}</span>${center}<span class="c br">${v}<br>${s}</span>`;
    $('rule').className = 'rule ' + cls + (isNew ? '' : ' keep');
    $('rule').innerHTML = `<b>${esc(title)}</b><span>${drawer ? `<span class="who">${esc(drawer.name)}</span> : ` : ''}${esc(txt)}</span>`;
    if (isNew && !calm) {
      $('rule').style.opacity = 0; // la règle apparaît quand la carte atterrit
      flyIn(() => { $('rule').style.opacity = ''; land(!'2345'.includes(v)); });
    } else {
      $('inner').classList.remove('down');
      if (isNew) land(false);
    }
  } else {
    $('inner').getAnimations().forEach(a => a.cancel());
    $('inner').classList.add('down');
    $('rule').className = 'rule';
    $('rule').style.opacity = '';
    $('rule').innerHTML = '<span>Que la partie commence ! Touche le paquet ou le bouton pour piocher.</span>';
  }
  lastKey = key;

  // Choix du porteur du totem (seulement pour celui qui vient de piocher le Roi de cœur)
  $('pick').innerHTML = S.card === 'R♥' && S.drawer === me
    ? S.players.filter(p => p.id !== me).map(p => `<button data-t="${p.id}">🗿 ${esc(p.name)}</button>`).join('')
    : '';

  if (S.totem) {
    const tours = Math.ceil(S.totem.left / Math.max(1, S.players.length));
    $('totem').innerHTML = `🗿 <b>${esc(S.totem.holder)}</b> porte le totem · encore ${tours} tour${tours > 1 ? 's' : ''}`;
    $('totem').classList.remove('hide');
  } else $('totem').classList.add('hide');

  const myTurn = !!cur && cur.id === me;
  drawDeck(myTurn);
  $('drawBtn').disabled = !myTurn || busy;
  $('drawBtn').classList.toggle('go', myTurn);
  $('drawBtn').textContent = myTurn ? '🔥 À toi ! Piocher' : `Au tour de ${cur ? cur.name : '…'}`;
  if (myTurn && !wasMyTurn && navigator.vibrate) navigator.vibrate(120);
  wasMyTurn = myTurn;
  $('info').textContent = `🂠 ${S.left} carte${S.left > 1 ? 's' : ''} restante${S.left > 1 ? 's' : ''}`;
}

async function post(a, data = {}) {
  const r = await fetch('/action/' + a, { method: 'POST', body: JSON.stringify({ id: me, ...data }) });
  const j = await r.json();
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
$('shareBtn').onclick = () => navigator.share({ title: 'Gorgée Royale 👑🍻', text: 'Viens jouer à Gorgée Royale !', url: location.origin }).catch(() => {});
// Petit signal toutes les 5 min : l'hébergeur gratuit ne met pas le jeu en veille pendant la partie
setInterval(() => fetch('/ping').catch(() => {}), 5 * 60 * 1000);
$('lobbyList').onclick = e => {
  const b = e.target.closest('[data-k]');
  if (b && confirm('Retirer ce joueur ?')) post('kick', { target: b.dataset.k });
};
$('pick').onclick = e => { const t = e.target.closest('button'); if (t) post('totem', { target: t.dataset.t }); };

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

SUITS = ['♥', '♦', '♠', '♣']
VALUES = ['2', '3', '4', '5', 'V', 'D', 'R', 'A']
JOKERS = []  # JOKERS : à définir plus tard (ex. 'JK1')


def new_deck():
    d = [v + s for s in SUITS for v in VALUES] + JOKERS
    random.shuffle(d)
    return d


state = {'players': [], 'turn': 0, 'deck': new_deck(), 'card': None, 'drawer': None, 'totem': None, 'started': False}
lock = threading.Lock()
cond = threading.Condition(lock)
version = 0


def public_obj():
    s = dict(state)
    s['left'] = len(s.pop('deck'))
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
        ps.pop(idx)
        if idx < state['turn']:
            state['turn'] -= 1
        if state['turn'] >= len(ps):
            state['turn'] = 0
        return {}
    if a == 'start':
        if len(ps) < 2:
            return {'error': 'Il faut au moins 2 joueurs'}
        state.update(deck=new_deck(), card=None, drawer=None, totem=None, turn=0, started=True)
        return {}
    if a == 'draw':
        if not state['started'] or not me or idx != state['turn']:
            return {'error': "Ce n'est pas ton tour"}
        if not state['deck']:
            state['deck'] = new_deck()
        if state['totem']:
            state['totem']['left'] -= 1
            if state['totem']['left'] <= 0:
                state['totem'] = None
        state['card'] = state['deck'].pop()
        state['drawer'] = me['id']
        state['turn'] = (state['turn'] + 1) % len(ps)
        return {}
    if a == 'skip':
        if ps:
            state['turn'] = (state['turn'] + 1) % len(ps)
        return {}
    if a == 'totem':
        target = next((p for p in ps if p['id'] == body.get('target')), None)
        if not me or state['card'] != 'R♥' or state['drawer'] != me['id'] or not target:
            return {'error': 'Impossible'}
        state['totem'] = {'holder': target['name'], 'left': 2 * len(ps)}  # 2 tours
        return {}
    if a == 'reset':  # nouvelle partie : retour au salon
        state.update(deck=new_deck(), card=None, drawer=None, totem=None, turn=0, started=False)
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
        with cond:
            out = act(self.path[8:], body)
            version += 1
            out['state'] = public_obj()  # le joueur qui agit reçoit tout de suite le nouvel état
            data = json.dumps(out, ensure_ascii=False).encode()
            cond.notify_all()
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
