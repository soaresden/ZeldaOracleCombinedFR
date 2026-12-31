/* L'habillage : la mise en page (portrait, paysage), les doigts, la manette, les sauvegardes, les menus. */
'use strict';
const $ = s => document.querySelector(s);
const TOUCHES = ['up', 'down', 'left', 'right', 'A', 'B', 'start', 'select'];
let jeu, version = '', grosseur = 1;                        // (grosseur : la taille d'un pixel du jeu)

let ouverte = null, avantOptions = '';

/* ---- Ranger et relire (par l'appli Android ; dans un navigateur, pour les essais, la mémoire de la page) ---- */
const enTexte = o => { let s = ''; for (let i = 0; i < o.length; i += 32768) s += String.fromCharCode.apply(null, o.subarray(i, i + 32768)); return btoa(s); };
const enOctets = t => Uint8Array.from(atob(t), c => c.charCodeAt(0));
const boite = window.Oracles || (() => {
  const gros = {};                                          // (les ROM n'entrent pas dans le stockage de la page)
  return {
    ecrire: (nom, t) => { try { localStorage.setItem('oracles-' + nom, t); } catch (e) { gros[nom] = t; } return true; },
    lire: nom => gros[nom] || localStorage.getItem('oracles-' + nom),
    exporter: (nom, t) => { const a = document.createElement('a'); a.href = 'data:application/octet-stream;base64,' + t; a.download = nom; a.click(); },
    tic: () => {}, bas: () => {}, entree: () => {}
  };
})();
function relire(nom) { const t = boite.lire(nom); try { return t ? enOctets(t) : null; } catch (e) { return null; } }
const reglages = Object.assign({ son: true, vibre: true, image: 'net' }, JSON.parse(localStorage.getItem('reglages') || '{}'));

/* ---- La mise en page : tout se mesure en « gros pixels » (u), pour que tout le décor ait le même grain ---- */
function ranger() {
  const r = window.devicePixelRatio || 1, cadre = document.documentElement.getBoundingClientRect();   // (innerWidth est arrondi)
  const W = Math.round(cadre.width * r), H = Math.round(cadre.height * r);
  if (!W || !H) return;                                             // (l'appli s'ouvre parfois avant d'avoir une taille : « resize » suivra)
  const bord = c => { const d = document.createElement('div'); d.style.cssText = `position:fixed;visibility:hidden;height:env(safe-area-inset-${c})`; document.body.append(d); const h = d.offsetHeight * r; d.remove(); return h; };
  const haut = bord('top'), bas = bord('bottom'), gauche = bord('left'), droite = bord('right');
  // des pixels tous de la même taille ; Eagle, lui, peut remplir l'écran
  const entier = k => { const e = Math.max(1, Math.floor(k)); return reglages.image !== 'eagle' || e / k >= 0.9 ? e : k; };
  const place = (el, x, y, l, h) => { const s = $(el).style; s.left = x / r + 'px'; s.top = y / r + 'px'; s.width = l / r + 'px'; if (h) s.height = h / r + 'px'; };
  const doigts = !document.body.classList.contains('sansdoigts');
  let u, k, X, Y, roues;
  if (H >= W) {
    k = entier(Math.min(W / 160, (H - haut - bas) * (doigts ? 0.56 : 0.8) / 144));
    X = Math.round((W - 160 * k) / 2);
    if (X <= 2) X = 0;                                              // (la largeur annoncée déborde parfois d'un ou deux points)
    const R0 = H - haut - bas - 144 * k;
    u = Math.max(2, Math.floor(Math.min(W / 158, R0 / 137)));
    const logo = R0 >= 150 * u;
    Y = Math.round(haut + 4 * u);
    const y = Y + 144 * k + 4 * u, R = H - bas - y;               // la place qui reste sous le jeu
    const tete = (logo ? 46 : 36) * u, pied = 25 * u;
    const c = y + tete + (R - tete - pied) / 2;                       // le milieu de la croix et des boutons
    $('#logo').hidden = !logo;
    if (logo) place('#logo', 5 * u, y + 5 * u, 110 * u, 37 * u);
    place('#menu', W - 41 * u, y + (logo ? 7 : 2) * u, 38 * u);
    const mx = Math.min(8 * u, (W - 146 * u) / 2);
    place('#croix', mx, c - 31 * u, 62 * u, 62 * u);
    place('#a', W - mx - 40 * u, c - 34 * u, 40 * u, 40 * u);
    place('#b', W - mx - 77 * u, c - 6 * u, 40 * u, 40 * u);
    place('#select', W / 2 - 54 * u, H - bas - 22 * u, 50 * u, 17 * u);
    place('#start', W / 2 + 6 * u, H - bas - 22 * u, 44 * u, 17 * u);
    roues = [[mx + 31 * u, c], [W - mx - 38 * u, c]];
  } else {
    const cote = doigts ? Math.max(84 * 2, 0.17 * W) : 0;
    k = entier(Math.min((H - haut - bas) / 144, (W - 2 * cote - gauche - droite) / 160));
    const libre = (W - 160 * k) / 2;
    X = Math.round(libre); Y = Math.round(haut + (H - haut - bas - 144 * k) / 2);
    const m = Math.max(gauche, droite), S = libre - m;             // la place de chaque côté
    u = Math.max(2, Math.floor(Math.min(S / 90, (H - haut - bas) / 124)));
    const c = haut + (H - haut - bas) * 0.52, x = W - m - (S - 5 * u) / 2;   // (5 u : le cadre du jeu)
    $('#logo').hidden = true;
    place('#croix', m + (S - 67 * u) / 2, c - 31 * u, 62 * u, 62 * u);
    place('#a', x - 1.5 * u, c - 34 * u, 40 * u, 40 * u);
    place('#b', x - 38.5 * u, c - 6 * u, 40 * u, 40 * u);
    place('#select', m + (S - 55 * u) / 2, H - bas - 24 * u, 50 * u, 17 * u);
    place('#start', x - 22 * u, H - bas - 24 * u, 44 * u, 17 * u);
    place('#menu', W - m - 42 * u, haut + 3 * u, 38 * u);
    roues = doigts ? [[m + (S - 5 * u) / 2, c], [x, c]] : [];
  }
  place('#ecran', X, Y, 160 * k, 144 * k);
  grosseur = k;
  if (jeu) { jeu.rendu.regler(reglages.image, k); jeu.montrer(); }
  if (ouverte === 'image') lesRendus();
  if (ouverte === 'famille') montrerApercu();
  document.documentElement.style.setProperty('--u', u / r + 'px');
  peindre(W, H, u, X, Y, k, doigts ? roues : []);
  zones = null;
  document.body.classList.remove('attente');
}

/** Le décor : le fond de l'écran titre continue autour du jeu. À gauche Ages (orange, un cadran), à droite Seasons
    (bleu, la roue des saisons) ; autour du jeu, un cadre violet et cyan d'un côté, rouge et or de l'autre. */
const SAISONS = [['#f078b0', '#ffc4de'], ['#48b858', '#a4ea78'], ['#ec7c1c', '#ffbe5a'], ['#c4e8ff', '#ffffff']];   // printemps, été, automne, hiver
function peindre(W, H, u, X, Y, k, roues) {
  const w = Math.ceil(W / u), h = Math.ceil(H / u), toile = $('#fond'), g = toile.getContext('2d');
  toile.width = w; toile.height = h;
  toile.style.width = w * u / devicePixelRatio + 'px'; toile.style.height = h * u / devicePixelRatio + 'px';
  const point = (x, y, c) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), 1, 1); };
  // les coups de pinceau, en tournant autour du jeu
  const ORANGE = [[216, 88, 0], [242, 116, 26], [255, 164, 66], [255, 206, 140]], BLEU = [[56, 112, 216], [80, 146, 248], [138, 190, 252], [206, 232, 255]];
  const im = g.createImageData(w, h), cx = (X + 80 * k) / u, cy = (Y + 72 * k) / u, grand = Math.hypot(w, h) / 2, mi = Math.round(cx);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const a = x + 0.5 - cx, b = y + 0.5 - cy, d = Math.hypot(a, b) / grand, t = Math.atan2(b, a);
    const v = (d - 0.55) * 0.6 + 0.3 * Math.sin(d * 24 + Math.sin(t * 3 + d * 4) * 2.2) + 0.14 * Math.sin(t * 13 - d * 17) + ((x + y) % 2 ? 0.05 : -0.05) + (x % 2 && y % 2 ? 0.05 : 0);
    const c = (x < mi ? ORANGE : BLEU)[v < -0.24 ? 0 : v < 0.2 ? 1 : v < 0.46 ? 2 : 3], i = (y * w + x) * 4;
    im.data[i] = c[0]; im.data[i + 1] = c[1]; im.data[i + 2] = c[2]; im.data[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  // le hasard, toujours le même
  let n = 11; const hasard = m => (n = (n * 1103515245 + 12345) % 2147483648, Math.floor(n / 65536) % m);
  // les grains de sable du temps, et ce qui tombe à chaque saison : pétales, feuilles, neige
  for (let i = 0; i < w * h / 620; i++) {
    const x = hasard(w), y = hasard(h);
    if (x < mi - 2) { point(x, y, '#fff0c8'); if (i % 4 === 0) for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) point(x + a, y + b, '#ffd070'); }
    else if (x > mi + 2) { const s = SAISONS[i % 4]; point(x, y, s[1]); point(x + 1, y, s[0]); if (i % 4 < 3) point(x, y + 1, s[0]); else { point(x - 1, y, s[0]); point(x, y + 1, s[0]); point(x, y - 1, s[0]); } }
  }
  // derrière la croix, un cadran ; derrière A et B, la roue des saisons
  const anneau = (x0, y0, r0, r1, couleur) => { for (let y = -r1; y <= r1; y++) for (let x = -r1; x <= r1; x++) { const d = Math.hypot(x, y); if (d <= r1 && d >= r0) { const c = couleur(x, y, d); if (c) point(x0 + x, y0 + y, c); } } };
  if (roues.length) {
    const [[ax, ay], [sx, sy]] = roues.map(p => p.map(v => Math.round(v / u))), R = 37;
    anneau(ax, ay, R - 5, R, (x, y, d) => {
      if (d > R - 1 || d < R - 4) return '#48107c';
      const heure = Math.abs((Math.atan2(y, x) / (Math.PI / 6) + 0.5 + 12) % 1 - 0.5);
      return heure < 0.07 ? '#e8fbff' : '#54b8e8';
    });
    anneau(sx, sy, R - 5, R, (x, y, d) => {
      if (d > R - 1 || d < R - 4) return '#7a0814';
      if (Math.min(Math.abs(x - y), Math.abs(x + y)) < 1.5) return '#ffe882';
      return SAISONS[y < -Math.abs(x) ? 0 : x > Math.abs(y) ? 1 : y > Math.abs(x) ? 2 : 3][d > R - 2.4 ? 1 : 0];
    });
  }
  // le cadre du jeu, comme la plaque du titre
  const x0 = Math.floor(X / u), y0 = Math.floor(Y / u), x1 = Math.ceil((X + 160 * k) / u), y1 = Math.ceil((Y + 144 * k) / u);
  [[5, '#140c24', '#140c24'], [4, '#54b8e8', '#e2ac1c'], [3, '#6828ac', '#c02424'], [2, '#480e80', '#960a16'], [1, '#140c24', '#140c24']].forEach(([e, c, d]) => {
    g.fillStyle = c; g.fillRect(x0 - e, y0 - e, mi - x0 + e, y1 - y0 + 2 * e);
    g.fillStyle = d; g.fillRect(mi, y0 - e, x1 - mi + e, y1 - y0 + 2 * e);
  });
  g.fillStyle = '#beF0ff'; g.fillRect(x0 - 4, y0 - 4, mi - x0 + 4, 1); g.fillStyle = '#ffe882'; g.fillRect(mi, y0 - 4, x1 - mi + 4, 1);
}

/* ---- Les doigts : on peut glisser d'un bouton à l'autre, et tenir A et B ensemble du même pouce ---- */
let zones = null;
const doigts = new Map(), clavier = new Set(), tenues = new Set(), depuis = {};
let manette = new Set();
const enMenu = () => !$('#voile').hidden;

function mesurer() {
  zones = {};
  for (const id of ['croix', 'a', 'b', 'start', 'select']) { const c = $('#' + id).getBoundingClientRect(); zones[id] = { x: c.x + c.width / 2, y: c.y + c.height / 2, l: c.width / 2, h: c.height / 2 }; }
}

function sousLeDoigt(d) {
  if (!zones) mesurer();
  const z = zones, dx = d.x - z.croix.x, dy = d.y - z.croix.y, loin = Math.hypot(dx, dy);
  if (d.debut === undefined) d.debut = loin < z.croix.l * 1.35 ? 'croix' : 'boutons';
  if (d.debut === 'croix') {
    // le pouce parti de la croix y reste, même s'il déborde ; huit directions
    if (loin < z.croix.l * 0.2) return [];
    const t = [], a = Math.abs(dx) / loin, b = Math.abs(dy) / loin;
    if (a > 0.42) t.push(dx < 0 ? 'left' : 'right');
    if (b > 0.42) t.push(dy < 0 ? 'up' : 'down');
    return t;
  }
  const da = Math.hypot(d.x - z.a.x, d.y - z.a.y) / z.a.l, db = Math.hypot(d.x - z.b.x, d.y - z.b.y) / z.b.l;
  if (Math.min(da, db) < 1.45) return Math.abs(da - db) < 0.3 ? ['A', 'B'] : [da < db ? 'A' : 'B'];
  // (Start et Select ensemble : la sauvegarde du jeu ; entre les deux, un seul pouce suffit)
  const s = z.select, t = z.start;
  if (Math.abs(d.y - s.y) < s.h + 12 && s.x < t.x && d.x > s.x + s.l - 2 && d.x < t.x - t.l + 2 && t.x - s.x < s.l + t.l + 60) return ['start', 'select'];
  for (const id of ['start', 'select']) if (Math.abs(d.x - z[id].x) < z[id].l + 8 && Math.abs(d.y - z[id].y) < z[id].h + 12) return [id];
  return [];
}

function appliquer() {
  const veut = new Set([...clavier, ...manette]);
  for (const d of doigts.values()) for (const t of sousLeDoigt(d)) veut.add(t);
  if (veut.has('left') && veut.has('right')) { veut.delete('left'); veut.delete('right'); }
  if (veut.has('up') && veut.has('down')) { veut.delete('up'); veut.delete('down'); }
  let neuve = false;
  for (const t of TOUCHES) {
    const oui = veut.has(t);
    if (oui === tenues.has(t)) continue;
    if (oui) { tenues.add(t); depuis[t] = performance.now(); neuve = true; }
    else {
      // un appui dure au moins trois images : le jeu ne lit les touches qu'une fois par image
      const reste = 55 - (performance.now() - depuis[t]);
      if (reste > 0) { setTimeout(appliquer, reste + 1); continue; }
      tenues.delete(t);
    }
    if (jeu) jeu.touche(t, oui);
    const el = ['up', 'down', 'left', 'right'].includes(t) ? $(`.fl[data-t=${t}]`) : $('#' + t.toLowerCase());
    el.classList.toggle('on', oui);
  }
  if (neuve && reglages.vibre && doigts.size) boite.tic();
}
function toutLacher() { doigts.clear(); clavier.clear(); sansStick.clear(); relaches.clear(); manette = new Set(); appliquer(); }

/* ---- Glisser depuis le bord gauche ou droit : Retour, comme dans les autres applis ---- */
// Android ne le fait pas à notre place : ses bords sont coupés (Jeu.java), sinon la croix ferait quitter le jeu. La page
// le fait donc elle-même : partout dans les menus et, pendant le jeu, à toute hauteur où il n'y a pas de bouton.
let glisse = null;
function boutonACote(x, y) {
  if (enMenu() || document.body.classList.contains('sansdoigts')) return false;
  if (!zones) mesurer();
  return Object.values(zones).some(z => (z.x < innerWidth / 2) === (x < innerWidth / 2) && Math.abs(y - z.y) < z.h * 1.45);
}
const FLECHE = document.createElement('div');
FLECHE.id = 'fleche'; FLECHE.textContent = '<'; document.body.append(FLECHE);
for (const nom of ['touchstart', 'touchmove', 'touchend', 'touchcancel'])
  document.addEventListener(nom, e => {
    const t = e.changedTouches[0], sens = t.clientX < 28 ? 1 : t.clientX > innerWidth - 28 ? -1 : 0;
    if (nom === 'touchstart') glisse = e.touches.length === 1 && sens && !boutonACote(t.clientX, t.clientY) ? { id: t.identifier, sens, x: t.clientX, y: t.clientY, loin: false } : null;
    else if (glisse && t.identifier === glisse.id) {
      const l = (t.clientX - glisse.x) * glisse.sens, h = Math.abs(t.clientY - glisse.y), fini = nom === 'touchend' && glisse.loin;
      glisse.loin = l > 44 && l > h;                        // (revenir vers le bord avant de lâcher : on annule)
      if (nom !== 'touchmove' || h > 60 && h > l) glisse = null;
      if (fini) { if (reglages.vibre) boite.tic(); window.retour(); }
    }
    FLECHE.className = glisse && glisse.loin ? (glisse.sens > 0 ? 'vu' : 'vu adroite') : '';
    if (glisse) FLECHE.style.top = glisse.y + 'px';
  }, { passive: true });

for (const nom of ['touchstart', 'touchmove', 'touchend', 'touchcancel'])
  document.addEventListener(nom, e => {
    if (enMenu() || e.target.closest('#menu, #mot')) return;
    e.preventDefault();
    if (nom === 'touchstart' && document.body.classList.contains('sansdoigts')) { document.body.classList.remove('sansdoigts'); ranger(); }
    if (jeu && jeu.marche && jeu.son.ctx.state !== 'running') jeu.son.reprendre();
    for (const t of e.changedTouches) {
      if (nom === 'touchstart') doigts.set(t.identifier, { x: t.clientX, y: t.clientY });
      else if (nom === 'touchmove') { const d = doigts.get(t.identifier); if (d && !(glisse && glisse.id === t.identifier)) { d.x = t.clientX; d.y = t.clientY; } }
      else doigts.delete(t.identifier);
    }
    appliquer();
  }, { passive: false });

/* ---- Clavier et manette Bluetooth (ou les boutons d'une console Android) ; dans les menus aussi ---- */
const CLAVIER = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', x: 'A', w: 'B', z: 'B', Enter: 'start', Shift: 'select' };
for (const nom of ['keydown', 'keyup']) document.addEventListener(nom, e => {
  const t = CLAVIER[e.key.length === 1 ? e.key.toLowerCase() : e.key];
  if (!t) return;
  if (enMenu()) {
    if (nom === 'keyup' || e.repeat) return;
    if (t !== 'start') { e.preventDefault(); auMenu(t); return; }
    const b = encadre();                                    // (Entrée appuie toute seule sur un bouton, mais pas sur un choix de fichier)
    if (b && b.tagName === 'LABEL') { e.preventDefault(); b.click(); }
    return;
  }
  e.preventDefault();
  if (nom === 'keydown') clavier.add(t); else clavier.delete(t);
  appliquer();
});
// Une manette sans stick, que le navigateur ne voit pas : la coquille Android dit ses boutons (Jeu.java, dispatchKeyEvent).
// Elle dit aussi ceux des manettes à stick : le navigateur les cache jusqu'au premier appui, qui serait perdu.
// Un bouton relâché reste tenu jusqu'à la lecture suivante : même le plus court des appuis est vu.
const sansStick = new Set(), relaches = new Set(); let unSansStick = false;
const lesManettes = () => [...(navigator.getGamepads ? navigator.getGamepads() : [])].filter(Boolean);
window.bouton = (i, oui, stick) => {
  if (!stick) unSansStick = true;
  if (!oui) relaches.add(i); else if (!stick || !lesManettes().length) { sansStick.add(i); relaches.delete(i); }
};
/** Une manette dont le bouton Select envoie « Retour » : c'est Select dans le jeu, et un pas en arrière dans les menus.
    Il ne sort jamais de l'appli, même sans jeu. */
window.retourManette = oui => { if (oui && enMenu() && !attente && ouverte !== 'roms') reculer(); else window.bouton(8, oui); };
let menuTenu = false, avantManette = new Set(), attendre = 0;
function lireManette() {
  const tenus = new Set(sansStick), pousse = new Set();     // (les numéros des boutons tenus ; le stick)
  for (const i of relaches) sansStick.delete(i);
  relaches.clear();
  let uneManette = unSansStick;
  for (const p of lesManettes()) {
    uneManette = true;
    const [x = 0, y = 0] = p.axes;
    p.buttons.forEach((b, i) => { if (b.pressed) tenus.add(i); });
    if (x < -0.5) pousse.add('left'); if (x > 0.5) pousse.add('right'); if (y < -0.5) pousse.add('up'); if (y > 0.5) pousse.add('down');
  }
  // la page « Boutons » attend un appui : il est pour elle, et ne compte qu'une fois relâché
  if (ecouter(tenus)) { avantManette = new Set(TOUCHES); menuTenu = true; return; }
  const veut = new Set([...demande(tenus), ...pousse]), menu = veut.delete('menu'), enJeu = !!jeu && !enMenu();
  lireRaccourcis(veut, enJeu);
  if (uneManette) lireVitesse(veut, enJeu);
  if (menu && !menuTenu && jeu) { if (enMenu()) fermer(); else { document.body.classList.add('auclavier'); ouvrir(); } }
  menuTenu = menu;
  if (enMenu()) {
    const t = performance.now();
    for (const d of veut) if (!avantManette.has(d)) { auMenu(d); attendre = t + 350; } else if (t > attendre && !['A', 'B', 'start', 'select'].includes(d)) { auMenu(d); attendre = t + 130; }
    avantManette = veut;
    return;
  }
  // un bouton tenu en sortant d'un menu ne compte pas : il faut le relâcher d'abord
  for (const d of [...avantManette]) { if (veut.has(d)) veut.delete(d); else avantManette.delete(d); }
  if (veut.size && !document.body.classList.contains('sansdoigts')) { document.body.classList.add('sansdoigts'); ranger(); }
  if ([...veut].join() !== [...manette].join()) { manette = veut; appliquer(); }
}
/** Dans un menu, ce que la croix encadre. Au premier lancement, c'est d'office « Choisir les fichiers ». */
const lesBoutons = () => [...document.querySelectorAll('.boite:not([hidden]) button:not([disabled]), .boite:not([hidden]) label')].filter(b => b.offsetParent && b.offsetWidth);
const encadre = () => lesBoutons().find(b => b === document.activeElement) || (ouverte === 'roms' ? $('#p-roms label') : null);
/** Appuyer dessus. Un fichier ne s'ouvre que sur une vraie touche ou un doigt, et la page ne fait que lire la manette :
    l'appli envoie alors une vraie touche Entrée (lue plus haut, avec le clavier). */
function appuyer(b) {
  if (b.tagName === 'LABEL' && !(navigator.userActivation || {}).isActive) boite.entree(); else b.click();
}
/** Dans un menu : la croix va au bouton le plus proche, A appuie, B revient. */
function auMenu(t) {
  const fleche = ['up', 'down', 'left', 'right'].includes(t), tous = lesBoutons(), b = encadre();
  if (!tous.length) return;                                 // (le jeu se prépare)
  document.body.classList.add('auclavier');
  if (ouverte === 'roms' && !fleche) t = 'A';               // (premier lancement : rien derrière, tous les boutons appuient)
  if (t === 'B') { reculer(); return; }
  if (t === 'A' && b) { appuyer(b); return; }
  if (!fleche && t !== 'A') return;
  const ici = tous.includes(document.activeElement) ? document.activeElement : null;
  if (!ici) { tous[0].focus(); return; }
  // le plus proche de ce côté-là, de bord à bord ; un bouton décalé de la ligne (ou de la colonne) passe après
  const r0 = ici.getBoundingClientRect(), debout = t === 'up' || t === 'down';
  const note = b => {
    const r = b.getBoundingClientRect(), devant = { up: r0.top - r.bottom, down: r.top - r0.bottom, left: r0.left - r.right, right: r.left - r0.right }[t];
    if (b === ici || devant < -4) return 1e9;
    const ecart = debout ? Math.max(r.left, r0.left) - Math.min(r.right, r0.right) : Math.max(r.top, r0.top) - Math.min(r.bottom, r0.bottom);
    return devant + (ecart > 0 ? 1000 + ecart * 4 : 0) + Math.abs(debout ? r.left + r.right - r0.left - r0.right : r.top + r.bottom - r0.top - r0.bottom) * 0.1;
  };
  const mieux = tous.reduce((m, b) => note(b) < note(m) ? b : m, ici);
  if (note(mieux) < 1e9) mieux.focus({ preventScroll: true });
}

/* ---- Les sauvegardes ---- */
const nomEtat = n => `${n}-${version}`;                 // un instant ne vaut que pour la version du jeu qui l'a fait
function garderPile() { jeu.pileChange = false; boite.ecrire('pile', enTexte(jeu.pile())); }
/** L'instant présent, pour reprendre là où on s'est arrêté. */
function garderAuto() { if (jeu) { garderPile(); boite.ecrire(nomEtat('auto'), enTexte(jeu.etat())); } }

function sauver(n) {
  const v = document.createElement('canvas'); v.width = 160; v.height = 144;
  v.getContext('2d').drawImage(jeu.rendu.nue(), 0, 0);
  const ok = boite.ecrire(nomEtat('place' + n), enTexte(jeu.etat()));
  if (ok) boite.ecrire(nomEtat('fiche' + n), btoa(JSON.stringify({ date: Date.now(), vue: v.toDataURL('image/png') })));
  dire(ok ? dit('C’est sauvé !', 'Saved!') : dit('Pas assez de place sur le téléphone', 'Not enough room on the phone'));
  lesPlaces();
}
const charger = n => remettreInstant('place' + n);
function remettreInstant(nom) {
  const etat = relire(nomEtat(nom)), avant = jeu.etat();
  if (!etat && nom === 'vite') { dire(dit('Rien de sauvé avec ce raccourci', 'Nothing saved with this shortcut yet')); return; }
  if (!etat || !jeu.remettre(etat)) { dire(dit('Cette sauvegarde ne se charge pas', 'This save cannot be loaded')); return; }
  jeu.image(); jeu.montrer(); garderAuto();
  if (enMenu()) fermer();                                   // (par le raccourci, on est déjà dans le jeu)
  dire(dit('Chargé.', 'Loaded.'), dit('Annuler', 'Undo'), () => { jeu.remettre(avant); garderAuto(); dire(dit('Comme avant.', 'As it was.')); });
}
function fiche(n) { try { return JSON.parse(atob(boite.lire(nomEtat('fiche' + n)) || '')); } catch (e) { return null; } }

/** Un bouton qui demande confirmation : le deuxième appui fait vraiment la chose. */
function deuxFois(bouton, question, faire) {
  let texte = '', sur = 0;
  bouton.calmer = () => { if (sur) { clearTimeout(sur); sur = 0; bouton.textContent = texte; bouton.classList.remove('sur'); } };
  bouton.onclick = () => {
    if (sur) { bouton.calmer(); faire(); return; }
    texte = bouton.textContent;
    bouton.textContent = question(); bouton.classList.add('sur');
    sur = setTimeout(bouton.calmer, 3000);
  };
}

function lesPlaces() {
  const liste = $('#places'); liste.textContent = '';
  for (let n = 1; n <= 4; n++) {
    const f = fiche(n), el = document.createElement('div');
    el.className = 'place';
    el.innerHTML = '<canvas width="160" height="144"></canvas><span></span><div class="deux"><button>' + dit('Sauver', 'Save') + '</button><button>' + dit('Charger', 'Load') + '</button></div>';
    const [sauve, charge] = el.querySelectorAll('button');
    if (f) {
      const im = new Image(); im.onload = () => el.querySelector('canvas').getContext('2d').drawImage(im, 0, 0); im.src = f.vue;
      el.querySelector('span').textContent = new Date(f.date).toLocaleString(dit('fr-FR', /^fr/i.test(navigator.language || 'fr') ? 'en-GB' : navigator.language), { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
      deuxFois(sauve, () => dit('Sûr ?', 'Sure?'), () => sauver(n));
      charge.onclick = () => charger(n);
    } else {
      el.querySelector('span').textContent = dit('Place ' + n + ' : vide', 'Slot ' + n + ': empty');
      sauve.onclick = () => sauver(n);
      charge.disabled = true;
    }
    liste.append(el);
  }
}

/** Une vraie sauvegarde du jeu : 32 Ko, avec la marque d'une partie d'Ages (Z21216-0) ou de Seasons (Z11216-0). */
function bonneSauvegarde(o) {
  if (o.length < 32768 || o.length > 32768 + 512) return null;     // (certains émulateurs ajoutent l'heure à la fin)
  const t = String.fromCharCode.apply(null, o.subarray(0, 32768));
  return /Z[12]1216-0/.test(t) ? o.slice(0, 32768) : null;
}
$('#importer').onchange = async () => {
  const champ = $('#importer'), f = champ.files[0];
  if (!f) return;
  const o = bonneSauvegarde(new Uint8Array(await f.arrayBuffer()));
  champ.value = '';
  if (!o) { dire(dit('Ce n’est pas une sauvegarde de ce jeu', 'This is not a save from this game')); return; }
  const avant = jeu.pile(), etat = jeu.etat();
  film.length = 0;
  jeu.naitre(); jeu.remettrePile(o); garderAuto(); fermer();
  dire(dit('Sauvegarde importée.', 'Save imported.'), dit('Annuler', 'Undo'), () => { jeu.remettrePile(avant); jeu.remettre(etat); garderAuto(); dire(dit('Comme avant.', 'As it was.')); });
};
window.exporte = oui => dire(oui ? dit('Le .sav est rangé.', 'The .sav is saved.') : dit('Le .sav n’a pas pu être écrit', 'The .sav could not be written'));
$('#exporter').onclick = () => boite.exporter('Zelda Oracles Combined.sav', enTexte(jeu.pile()));

/* ---- L'image : trois rendus, montrés sur la partie en cours ---- */
function lesRendus() {
  const liste = $('#rendus'); liste.textContent = '';
  for (const r of RENDUS) {
    const b = document.createElement('button');
    b.innerHTML = '<canvas></canvas><span><b></b><i></i></span>';
    b.querySelector('b').textContent = dit(r.fr, r.en); b.querySelector('i').textContent = dit(r.frDesc, r.enDesc);
    b.classList.toggle('choisi', reglages.image === r.id);
    b.onclick = () => { reglages.image = r.id; montrerReglages(); ranger(); };
    liste.append(b);
  }
  RENDUS.forEach((r, n) => jeu.rendu.vignette(liste.children[n].firstChild, r.id, grosseur));
  if (document.body.classList.contains('auclavier')) $('#rendus .choisi').focus({ preventScroll: true });
}

/* ---- Les menus ---- */
function page(nom) {
  const avant = ouverte;
  oublierAttente();
  for (const b of document.querySelectorAll('.boite')) b.hidden = b.id !== 'p-' + nom;
  ouverte = nom; $('#voile').hidden = false;
  if (document.body.classList.contains('auclavier')) { const b = $(`#p-${nom} button[data-page="${avant}"]`) || $(`#p-${nom} label.gros, #p-${nom} button:not(.retour):not([disabled])`); if (b) b.focus({ preventScroll: true }); }
}
function ouvrir() { if (!jeu || enMenu()) return; toutLacher(); jeu.arreter(); garderAuto(); montrerMaj(); avantOptions = JSON.stringify(config); page('pause'); }
function fermer() {
  if (!jeu) return;
  if (JSON.stringify(config) !== avantOptions) { appliquerOptions(); return; }
  oublierAttente();
  $('#voile').hidden = true; ouverte = null;
  if (document.visibilityState === 'visible') jeu.jouer();
}
function reculer() {
  if (ouverte === 'famille') { montrerFamilles(); page('options'); }
  else if (ouverte === 'pause') fermer();
  else if (jeu && ouverte) page('pause');
}
/** Les options changées : la partie continue au même endroit. */
async function appliquerOptions() {
  garderConfig();
  const etat = jeu.etat(), pile = jeu.pile();
  avantOptions = JSON.stringify(config);
  try {
    jeu.rom = await fabriquer();
    jeu.naitre(); jeu.remettrePile(pile); jeu.remettre(etat);
    garderAuto(); fermer();
    dire(dit('C’est réglé !', 'All set!'));
  } catch (e) { dire(e.message); }
}
let minuterie;
function dire(texte, bouton, faire) {
  const m = $('#mot'); m.textContent = texte; clearTimeout(minuterie);
  if (bouton) { const b = document.createElement('button'); b.textContent = bouton; b.onclick = faire; m.append(b); }
  m.classList.add('vu'); minuterie = setTimeout(() => m.classList.remove('vu'), bouton ? 6000 : 1800);
}
function montrerReglages() {
  $('#son').textContent = dit('Son : ', 'Sound: ') + (reglages.son ? dit('oui', 'on') : dit('non', 'off')); $('#vibre').textContent = dit('Vibreur : ', 'Vibrate: ') + (reglages.vibre ? dit('oui', 'on') : dit('non', 'off'));
  if (jeu) jeu.son.muet(!reglages.son);
  localStorage.setItem('reglages', JSON.stringify(reglages));
}
/** Le bouton 🇬🇧/🇫🇷 : les menus changent de langue sur place, le jeu n'y perd rien. */
function changerLangue() {
  localStorage.setItem('sb.lang', dit('en', 'fr'));
  enFrancais = !enFrancais;
  for (const b of document.querySelectorAll('.sur')) b.calmer();
  $('#mot').classList.remove('vu'); $('#verdict').textContent = '';
  traduire(); montrerRoms(); montrerReglages();
  if (catalogue && !$('#majfaire').disabled) montrerMaj();   // (grisé : une mise à jour se télécharge, son texte suit tout seul)
}
for (const b of document.querySelectorAll('.drapeau')) b.onclick = changerLangue;
$('#menu').onclick = ouvrir;
$('#reprendre').onclick = fermer;
$('#jouer').onclick = fermer;
$('#son').onclick = () => { reglages.son = !reglages.son; montrerReglages(); };
$('#vibre').onclick = () => { reglages.vibre = !reglages.vibre; montrerReglages(); };
for (const b of document.querySelectorAll('.retour')) b.onclick = reculer;
for (const b of document.querySelectorAll('[data-page]')) b.onclick = () => { const p = b.dataset.page; if (p === 'places') lesPlaces(); else if (p === 'options') montrerFamilles(); else if (p === 'boutons') montrerBoutons(); page(p); if (p === 'image') lesRendus(); };
deuxFois($('#zero'), () => dit('Sûr ? Appuie encore', 'Sure? Tap again'), () => { const pile = jeu.pile(); jeu.naitre(); jeu.remettrePile(pile); fermer(); });

/** Le bouton Retour du téléphone : ouvrir la pause, revenir d'une page, puis mettre l'appli de côté. */
window.retour = () => { if (jeu && !enMenu()) ouvrir(); else if (ouverte === 'pause' || ouverte === 'roms' || (!jeu && ouverte === 'options')) boite.bas(); else reculer(); };
/** L'appli passe derrière une autre : tout garder, et se taire. */
window.partir = () => { if (!jeu) return; toutLacher(); garderAuto(); jeu.arreter(); };
window.revenir = () => { if (jeu && !enMenu()) jeu.jouer(); };
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') window.partir(); else window.revenir(); });
document.addEventListener('touchstart', () => document.body.classList.remove('auclavier'), { passive: true });

/* ---- En route ---- */
const laVersion = () => 'zoc-' + catalogue.manifeste.game.targetCrc32;
addEventListener('resize', ranger);
ranger();
(async () => {
  setInterval(lireManette, 16);
  await choisirCatalogue();
  const connu = lireConfig();
  await trouverLesJeux();
  if (!connu) {                                             // la première fois : les options, avant de jouer
    lireConfig();                                           // (le bouton 🇬🇧/🇫🇷 a pu servir entre-temps)
    montrerFamilles(); page('options');
    $('#p-options .retour').hidden = true;
    await new Promise(fini => { $('#jouer').onclick = fini; });
    $('#jouer').onclick = fermer; $('#p-options .retour').hidden = false;
    garderConfig();
  }
  $('#voile').hidden = false; for (const b of document.querySelectorAll('.boite')) b.hidden = true;
  await new Promise(f => setTimeout(f, 30));               // (laisser l'écran se dessiner)
  const rom = await fabriquer();
  version = laVersion();
  jeu = await Noyau.ouvrir(rom, $('#ecran'));
  ranger();
  const pile = relire('pile'), auto = relire(nomEtat('auto'));
  if (pile) jeu.remettrePile(pile);
  if (auto) jeu.remettre(auto);
  montrerReglages();
  $('#voile').hidden = true; ouverte = null;
  if (document.visibilityState === 'visible') jeu.jouer();
  setInterval(() => { if (jeu.marche && jeu.pileChange) garderPile(); }, 1500);
  setInterval(() => { if (jeu.marche) garderAuto(); }, 30000);
  chercherMaj();
})().catch(e => { $('#mot').textContent = dit('Le jeu ne démarre pas : ', 'The game does not start: ') + e.message; $('#mot').classList.add('vu'); });
